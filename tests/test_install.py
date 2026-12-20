import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from install import apply, plan  # noqa: E402
from library import file_hashes, read_skill  # noqa: E402

SKILL = "efficient-coding"
OTHER = "smart-debugging"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()
        self.target = self.workspace / "test project"
        self.target.mkdir()
        self.source = self.workspace / "source"
        self.source.mkdir()
        for folder in ("skills", "profiles"):
            shutil.copytree(ROOT / folder, self.source / folder)
        shutil.copyfile(ROOT / "VERSION", self.source / "VERSION")
        self.git(self.target, "init", "-q")
        (self.target / "AGENTS.md").write_text("Project instructions\n", encoding="utf-8")
        self.destination = self.target / ".agents" / "skills"
        self.manifest = self.destination / ".ai-skills-burgers.json"
        self.source_skill = self.source / "skills" / SKILL

    def git(self, root, *args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

    def install(self, *args, succeeds=True, list_only=False):
        command = [sys.executable, str(ROOT / "scripts" / "install.py"), "--source", str(self.source)]
        if not list_only:
            command.extend(["--target", str(self.target)])
        result = subprocess.run(command + list(args), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if succeeds else 1, result.stdout + result.stderr)
        self.assertEqual((self.target / "AGENTS.md").read_text(encoding="utf-8"), "Project instructions\n")
        return result

    def installed(self):
        return json.loads(self.manifest.read_text(encoding="utf-8"))["skills"]

    def link(self, path, target, directory=False):
        try:
            path.symlink_to(target, target_is_directory=directory)
        except (NotImplementedError, OSError):
            self.skipTest("Symlinks not available")

    def snapshot(self):
        return {p.relative_to(self.destination).as_posix(): p.read_bytes()
                for p in self.destination.rglob("*") if p.is_file()}

    def test_list_and_no_implicit_install(self):
        result = self.install("--list", list_only=True)
        self.assertIn("core:", result.stdout)
        self.assertIn(SKILL, result.stdout)
        self.install(succeeds=False)
        self.assertFalse(self.destination.exists())

    def test_dry_run_changes_nothing(self):
        before = set(self.target.iterdir())
        output = self.install("--profile", "core", "--dry-run").stdout
        self.assertIn("Would install " + SKILL, output)
        self.assertEqual(set(self.target.iterdir()), before)

    def test_profile_copy_and_idempotence(self):
        reference = self.source_skill / "references" / "notes.md"
        reference.parent.mkdir()
        reference.write_text("Evidence.\n", encoding="utf-8")
        with (self.source_skill / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[Notes](references/notes.md)\n")
        self.install("--profile", "core", "--skills", "ui-ux-design")
        self.assertEqual(set(self.installed()), {SKILL, OTHER, "quality-control", "ui-ux-design"})
        copied = self.destination / SKILL / "references" / "notes.md"
        self.assertEqual(copied.read_bytes(), reference.read_bytes())
        self.assertEqual(self.installed()[SKILL]["files"]["references/notes.md"],
                         hashlib.sha256(reference.read_bytes()).hexdigest())
        timestamp = self.manifest.stat().st_mtime_ns
        self.assertIn("Already up to date", self.install("--profile", "core").stdout)
        self.assertEqual(self.manifest.stat().st_mtime_ns, timestamp)

    def test_update_and_explicit_removal(self):
        self.install("--skills", f"{SKILL},{OTHER}")
        old_digest = self.installed()[SKILL]["files"]["SKILL.md"]
        with (self.source_skill / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\nReview the new rule.\n")
        (self.source / "VERSION").write_text("0.1.1\n", encoding="utf-8")
        before = self.snapshot()
        self.install("--skills", SKILL, "--dry-run")
        self.assertEqual(before, self.snapshot())
        self.install("--skills", SKILL)
        self.assertNotEqual(self.installed()[SKILL]["files"]["SKILL.md"], old_digest)
        self.assertEqual(self.installed()[SKILL]["version"], "0.1.1")
        self.assertEqual(self.installed()[OTHER]["version"], "0.1.0")
        self.install("--remove", SKILL, "--dry-run")
        self.assertIn(SKILL, self.installed())
        self.install("--remove", SKILL)
        self.assertFalse((self.destination / SKILL).exists())
        self.assertEqual(set(self.installed()), {OTHER})

    def test_manifest_write_failure_rolls_back_changes(self):
        self.install("--skills", OTHER)
        installed = self.installed()
        before = self.snapshot()
        files = read_skill(self.source_skill)
        incoming = {SKILL: ({"version": "0.1.0", "commit": None, "files": file_hashes(files)}, files)}
        actions = plan(self.destination, installed, incoming, [OTHER])
        with patch.object(Path, "replace", side_effect=OSError("test manifest write failure")):
            with self.assertRaisesRegex(OSError, "test manifest write failure"):
                apply(self.destination, actions, installed, incoming, self.target)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(list(self.target.glob(".ai-skills-stage-*")), [])

    def test_conflict_preflights_entire_selection(self):
        self.install("--skills", OTHER)
        local_file = self.destination / OTHER / "SKILL.md"
        local_file.write_text("Local notes\n", encoding="utf-8")
        before = self.snapshot()
        result = self.install("--skills", f"{SKILL},{OTHER}", succeeds=False)
        self.assertIn("Local conflict", result.stderr)
        self.install("--remove", OTHER, succeeds=False)
        self.assertEqual(before, self.snapshot())

    def test_unmanaged_and_empty_directory_are_preserved(self):
        self.install("--skills", OTHER)
        unmanaged = self.destination / SKILL
        unmanaged.mkdir()
        (unmanaged / "SKILL.md").write_text("Local skill\n", encoding="utf-8")
        (self.destination / OTHER / "assets").mkdir()
        before = self.snapshot()
        self.install("--skills", SKILL, succeeds=False)
        self.install("--remove", SKILL, succeeds=False)
        self.install("--remove", OTHER, succeeds=False)
        self.assertTrue((self.destination / OTHER / "assets").is_dir())
        self.assertEqual(before, self.snapshot())

    def test_rejects_bad_target_and_skill_name(self):
        self.install("--skills", "../bad", succeeds=False)
        self.install("--skills", SKILL, "--target", str(self.target / "missing"), succeeds=False)
        self.install("--skills", SKILL, "--target", str(self.target / ".."), succeeds=False)
        (self.target / ".agents").write_text("local file", encoding="utf-8")
        self.install("--skills", SKILL, succeeds=False)
        self.assertFalse(self.destination.exists())

    def test_destination_symlink_is_rejected(self):
        outside = self.workspace / "outside"
        outside.mkdir()
        self.link(self.target / ".agents", outside, directory=True)
        self.install("--skills", SKILL, succeeds=False)
        self.assertEqual(list(outside.iterdir()), [])

    def test_ref_uses_committed_bytes_and_records_full_hash(self):
        self.git(self.source, "init", "-q")
        self.git(self.source, "add", ".")
        self.git(self.source, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "Initial version")
        commit = self.git(self.source, "rev-parse", "HEAD")
        self.git(self.source, "tag", "v0.1.0")
        committed = (self.source_skill / "SKILL.md").read_bytes()
        (self.source_skill / "SKILL.md").write_text("invalid working copy", encoding="utf-8")
        self.install("--skills", SKILL, "--ref", "v0.1.0")
        self.assertEqual((self.destination / SKILL / "SKILL.md").read_bytes(), committed)
        self.assertEqual(self.installed()[SKILL]["commit"], commit)
        self.install("--skills", SKILL, "--ref=--invalid", succeeds=False)

    def test_rejects_suspicious_file_and_symlink(self):
        assets = self.source_skill / "assets"
        assets.mkdir()
        sensitive = assets / ".env"
        sensitive.write_text("PRIVATE=example", encoding="utf-8")
        self.assertIn("sensitive", self.install("--skills", SKILL, succeeds=False).stderr)
        sensitive.unlink()
        self.link(assets / "readme.md", self.target / "AGENTS.md")
        self.assertIn("regular file", self.install("--skills", SKILL, succeeds=False).stderr)
        self.assertFalse(self.destination.exists())

    def test_blocks_malformed_manifest_and_lock(self):
        self.install("--skills", SKILL)
        self.manifest.write_text('{"schema": 1, "skills": {}, "skills": {}}', encoding="utf-8")
        self.assertIn("Duplicate", self.install("--skills", OTHER, succeeds=False).stderr)
        self.assertFalse((self.destination / OTHER).exists())
        lock = self.target / ".ai-skills-burgers.lock"
        lock.mkdir()
        self.assertIn("locked", self.install("--skills", OTHER, succeeds=False).stderr)
        self.assertTrue(lock.is_dir())


if __name__ == "__main__":
    unittest.main()
