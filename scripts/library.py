"""Shared rules for the v0.1 distribution format (Python standard library only)."""

import hashlib
import json
import re
from pathlib import Path

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
PORTABLE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
RESERVED = re.compile(r"(?i)(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?\Z")
RESOURCE_DIRS = {"references", "scripts", "assets"}
SECRET_NAME = re.compile(r"(?i)(?:^|[_.-])(?:env|secret[s]?|credential[s]?|token[s]?|password[s]?)(?:$|[_.-])")
SECRET_CONTENT = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|"
    rb"sk-(?:proj-)?[A-Za-z0-9_-]{24,}|AKIA[A-Z0-9]{16})"
)
LINK = re.compile(r"!?\[[^\]\n]+\]\(([^\s)]+)\)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_name(name):
    return isinstance(name, str) and len(name) <= 64 and NAME.fullmatch(name) is not None


def regular(path, directory=False):
    return not path.is_symlink() and (path.is_dir() if directory else path.is_file())


def check_resource(path):
    parts = path.split("/")
    require(
        all(PORTABLE.fullmatch(part) and not RESERVED.fullmatch(part)
            and not part.endswith(".") and not SECRET_NAME.search(part) for part in parts),
        f"Unsafe or sensitive resource path: {path}",
    )
    require(path == "SKILL.md" or (len(parts) > 1 and parts[0] in RESOURCE_DIRS),
            f"Unexpected skill resource: {path}")
    require(Path(path).suffix.lower() not in {".pem", ".key", ".p12", ".pfx", ".kdbx", ".ppk"},
            f"Sensitive file type: {path}")
    require(parts[-1].lower() not in {"id_rsa", "id_ed25519", "id_ecdsa", "id_dsa"},
            f"Sensitive file name: {path}")


def front_matter(contents, name):
    lines = contents.decode("utf-8").splitlines()
    require(bool(lines) and lines[0] == "---" and "---" in lines[1:],
            f"{name}: missing YAML front matter")
    end = lines.index("---", 1)
    attributes = {}
    # Library convention: the required standard fields use single-line YAML scalars.
    for line in lines[1:end]:
        key, separator, value = line.partition(": ")
        require(separator and key in {"name", "description"} and key not in attributes,
                f"{name}: expected one single-line name and description")
        if value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("'"):
            require(re.fullmatch(r"'(?:[^']|'')*'", value), f"{name}: invalid YAML quoting")
            value = value[1:-1].replace("''", "'")
        else:
            require(value and value[0] not in "-?:,[]{}#&*!|>@`%| \t"
                    and ": " not in value and " #" not in value and not value.endswith(":")
                    and not re.fullmatch(r"(?:true|false|null|yes|no|on|off|[0-9.]+|~)", value, re.I),
                    f"{name}: quote the YAML value")
        require(isinstance(value, str) and value.strip() and
                all(character.isprintable() for character in value), f"{name}: invalid {key}")
        attributes[key] = value
    require(attributes.get("name") == name, f"{name}: name must match the directory")
    require(1 <= len(attributes.get("description", "")) <= 1024, f"{name}: invalid description length")
    body = "\n".join(lines[end + 1:])
    require(body.strip() and len(lines) < 500, f"{name}: keep SKILL.md under 500 lines with a body")
    return body


def check_links(files, name):
    from posixpath import dirname, join, normpath
    from urllib.parse import unquote, urlsplit

    for path, contents in files.items():
        if not path.endswith(".md"):
            continue
        for match in LINK.finditer(contents.decode("utf-8")):
            url = urlsplit(match.group(1).strip("<>"))
            if not url.scheme and not url.netloc and url.path:
                destination = normpath(join(dirname(path), unquote(url.path)))
                require(destination in files, f"{name}/{path}: missing local link {url.path}")


def read_skill(directory):
    require(valid_name(directory.name) and regular(directory, directory=True),
            f"Invalid skill directory: {directory}")
    files = {}
    paths = set()
    directories = set()
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory).as_posix()
        check_resource(relative + "/placeholder" if relative in RESOURCE_DIRS else relative)
        require(relative.casefold() not in paths, f"Case-insensitive path collision: {relative}")
        paths.add(relative.casefold())
        if regular(path, directory=True):
            directories.add(relative)
            continue
        require(regular(path), f"Expected a regular file: {path}")
        contents = path.read_bytes()
        require(not SECRET_CONTENT.search(contents), f"Potential credential in {path}")
        files[relative] = contents
    require(all(any(file.startswith(directory + "/") for file in files) for directory in directories),
            f"{directory}: unexpected empty resource directory")
    require("SKILL.md" in files, f"{directory}: missing SKILL.md")
    front_matter(files["SKILL.md"], directory.name)
    check_links(files, directory.name)
    return files


def read_catalog(root):
    version_file = root / "VERSION"
    require(regular(version_file), "Missing or unsafe VERSION")
    version = version_file.read_text(encoding="utf-8").strip()
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Invalid VERSION")
    for folder in ("skills", "profiles"):
        require(regular(root / folder, directory=True), f"Missing or unsafe {folder}/ directory")
    skills = {path.name: read_skill(path) for path in sorted((root / "skills").iterdir())}
    require(skills, "No skills found")
    profiles = {}
    for path in sorted((root / "profiles").iterdir()):
        require(valid_name(path.stem) and path.suffix == ".json" and regular(path), f"Bad profile: {path}")
        names = json.loads(path.read_text(encoding="utf-8"))
        require(isinstance(names, list) and names and all(valid_name(name) and name in skills for name in names),
                f"{path}: expected a non-empty list of known skills")
        require(len(names) == len(set(names)) and len(names) < len(skills),
                f"{path}: use a selective profile with unique skills")
        profiles[path.stem] = names
    return version, profiles, skills


def file_hashes(files):
    return {path: hashlib.sha256(contents).hexdigest() for path, contents in sorted(files.items())}
