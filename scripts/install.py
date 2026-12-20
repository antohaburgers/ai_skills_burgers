#!/usr/bin/env python3
"""Install selected project-scoped Agent Skills from a local library checkout."""

import argparse
from contextlib import contextmanager, nullcontext
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

from library import check_resource, file_hashes, read_catalog, read_skill, regular, require, valid_name

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".ai-skills-burgers.json"
SHA = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")


def git(source, *args):
    return subprocess.run(["git", "-C", str(source), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


@contextmanager
def catalog_source(source, ref):
    if not ref:
        yield source, None
        return
    top = Path(os.fsdecode(git(source, "rev-parse", "--show-toplevel")).strip()).resolve()
    require(top == source, "--source must point to the checkout root when using --ref")
    commit = git(source, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    require(SHA.fullmatch(commit), "Could not resolve source to a full commit ID")
    archive = git(source, "archive", "--format=tar", commit, "--", "VERSION", "skills", "profiles")
    with tempfile.TemporaryDirectory(prefix="ai-skills-source-") as temp:
        root = Path(temp)
        with tarfile.open(fileobj=io.BytesIO(archive)) as entries:
            for entry in entries:
                parts = entry.name.split("/")
                require(parts[0] in {"VERSION", "skills", "profiles"} and
                        all(part not in {"", ".", ".."} and "\\" not in part and ":" not in part for part in parts),
                        f"Unsafe archive path: {entry.name}")
                path = root.joinpath(*parts)
                if entry.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    require(entry.isfile(), f"Unsupported archive entry: {entry.name}")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with entries.extractfile(entry) as stream:
                        path.write_bytes(stream.read())
        yield root, commit


def project_root(raw):
    require(".." not in raw.parts, f"Use a path without parent traversal: {raw}")
    target = Path(os.path.abspath(raw))
    for component in (*reversed(target.parents), target):
        require(regular(component, directory=True), f"Expected an existing directory without symlinks: {component}")
    return target


def check_directories(target):
    for directory in (target / ".agents", target / ".agents" / "skills"):
        if directory.exists() or directory.is_symlink():
            require(regular(directory, directory=True), f"Unsafe destination directory: {directory}")


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, f"Duplicate manifest key: {key}")
        result[key] = value
    return result


def read_manifest(path):
    if not path.exists() and not path.is_symlink():
        return {}
    require(regular(path), f"Unsafe manifest: {path}")
    document = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    require(isinstance(document, dict) and set(document) == {"schema", "skills"}
            and type(document["schema"]) is int and document["schema"] == 1
            and isinstance(document["skills"], dict), "Invalid manifest schema")
    for name, entry in document["skills"].items():
        require(valid_name(name) and isinstance(entry, dict) and set(entry) == {"version", "commit", "files"},
                "Invalid manifest skill entry")
        require(isinstance(entry["version"], str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", entry["version"]),
                f"Invalid manifest version: {name}")
        require(entry["commit"] is None or (isinstance(entry["commit"], str) and SHA.fullmatch(entry["commit"])),
                f"Invalid manifest commit: {name}")
        require(isinstance(entry["files"], dict) and "SKILL.md" in entry["files"], f"Missing hashes: {name}")
        for relative, digest in entry["files"].items():
            check_resource(relative)
            require(isinstance(digest, str) and DIGEST.fullmatch(digest), f"Invalid file hash: {name}/{relative}")
    return document["skills"]


def ensure_owned(path, entry):
    try:
        actual = file_hashes(read_skill(path))
    except (OSError, ValueError) as error:
        raise ValueError(f"Local conflict at {path}: {error}") from error
    require(actual == entry["files"], f"Local conflict at {path}: installed files have changed")


def plan(destination, installed, incoming, removals):
    actions = {}
    for name, (entry, files) in incoming.items():
        path = destination / name
        if name in installed:
            ensure_owned(path, installed[name])
            if entry != installed[name]:
                actions[name] = ("update", files)
        else:
            require(not path.exists() and not path.is_symlink(), f"Unmanaged skill already exists: {path}")
            actions[name] = ("install", files)
    for name in removals:
        require(name in installed, f"Cannot remove an unmanaged skill: {name}")
        ensure_owned(destination / name, installed[name])
        actions[name] = ("remove", None)
    return actions


@contextmanager
def target_lock(target):
    path = target / ".ai-skills-burgers.lock"
    try:
        path.mkdir()
    except FileExistsError as error:
        raise ValueError(f"Install already locked: {path}") from error
    try:
        yield
    finally:
        path.rmdir()


def apply(destination, actions, installed, incoming, target):
    next_manifest = installed.copy()
    stage = Path(tempfile.mkdtemp(prefix=".ai-skills-stage-", dir=target))
    preserve_stage = False
    try:
        for name, (action, files) in actions.items():
            if action == "remove":
                del next_manifest[name]
                continue
            next_manifest[name] = incoming[name][0]
            for relative, contents in files.items():
                path = stage / "new" / name / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(contents)
        staged_manifest = stage / "manifest.json"
        staged_manifest.write_text(
            json.dumps({"schema": 1, "skills": next_manifest}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        destination.mkdir(parents=True, exist_ok=True)
        backup = stage / "old"
        backup.mkdir()
        displaced = []
        placed = []
        try:
            for name, (action, _) in actions.items():
                path = destination / name
                if action != "install":
                    path.rename(backup / name)
                    displaced.append(name)
                if action != "remove":
                    (stage / "new" / name).rename(path)
                    placed.append(name)
            staged_manifest.replace(destination / MANIFEST)
        except (OSError, KeyboardInterrupt):
            try:
                for name in reversed(placed):
                    (destination / name).rename(stage / "new" / name)
                for name in reversed(displaced):
                    (backup / name).rename(destination / name)
            except (OSError, KeyboardInterrupt) as error:
                preserve_stage = True
                raise ValueError(f"Rollback interrupted; recover saved files from {stage}") from error
            raise
    finally:
        if not preserve_stage:
            shutil.rmtree(stage)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT, help="Local library checkout (default: this script's checkout)")
    parser.add_argument("--ref", help="Install from this local Git ref or full commit ID")
    parser.add_argument("--list", action="store_true", help="List source skills and profiles")
    parser.add_argument("--target", type=Path, help="Existing project root")
    parser.add_argument("--profile", help="Select a named profile")
    parser.add_argument("--skills", action="append", default=[], metavar="NAME[,NAME...]",
                        help="Select extra skills (repeatable)")
    parser.add_argument("--remove", action="append", default=[], metavar="NAME[,NAME...]",
                        help="Explicitly remove managed skills (repeatable)")
    parser.add_argument("--dry-run", action="store_true", help="Validate and show the plan without changing the target")
    return parser.parse_args()


def selected(values):
    names = [name.strip() for value in values for name in value.split(",")]
    require(all(valid_name(name) for name in names), "Invalid skill name")
    return dict.fromkeys(names)


def main():
    args = parse_args()
    require(not args.list or not (args.target or args.profile or args.skills or args.remove or args.dry_run),
            "--list accepts only source selection options")
    if args.remove and not (args.profile or args.skills or args.list):
        require(not args.ref, "--ref only applies to installation or listing")
        names = {}
        removals = selected(args.remove)
        incoming = {}
    else:
        source = project_root(args.source)
        with catalog_source(source, args.ref) as (root, commit):
            version, profiles, catalog = read_catalog(root)
        if args.list:
            print(f"Source: {version}" + (f" ({commit})" if commit else " (working tree)"))
            print("Skills: " + ", ".join(catalog))
            for profile, members in profiles.items():
                print(f"{profile}: {', '.join(members)}")
            return
        names = selected(args.skills)
        removals = selected(args.remove)
        if args.profile:
            require(args.profile in profiles, f"Unknown profile: {args.profile}")
            names.update(dict.fromkeys(profiles[args.profile]))
        require(all(name in catalog for name in names), "Unknown skill; use --list")
        incoming = {name: ({"version": version, "commit": commit, "files": file_hashes(catalog[name])}, catalog[name])
                    for name in names}
    require(args.target is not None and (names or removals), "Specify --target and a profile, skills or explicit removal")
    require(not (names.keys() & removals.keys()), "Cannot install and remove the same skill")
    target = project_root(args.target)
    destination = target / ".agents" / "skills"
    with nullcontext() if args.dry_run else target_lock(target):
        check_directories(target)
        installed = read_manifest(destination / MANIFEST)
        actions = plan(destination, installed, incoming, removals)
        if actions and not args.dry_run:
            apply(destination, actions, installed, incoming, target)
        for name, (action, _) in actions.items():
            print(f"{'Would ' if args.dry_run else ''}{action} {name}")
        if not actions:
            print("Already up to date.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError):
            error = error.stderr.decode(errors="replace").strip() or str(error)
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
