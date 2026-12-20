#!/usr/bin/env python3
"""Check the repository layout, v0.1 skill format, links and eval scenarios."""

import csv
from pathlib import Path
import sys

from library import check_links, read_catalog, regular, require

ROOT = Path(__file__).resolve().parents[1]
CORE = {
    "efficient-coding", "open-source-research", "smart-debugging", "project-architecture",
    "ui-ux-design", "ios-optimization", "quality-control", "github-deploy", "skill-evolution",
}
REQUIRED = {
    "README.md", "AGENTS.md", "CHANGELOG.md", "VERSION", "scripts/install.sh",
    "scripts/install.py", "scripts/library.py", "scripts/validate.py",
    "templates/AGENTS.append.md", "tests/test_install.py", "tests/skill-scenarios.tsv",
    "docs/evaluation.md", "docs/roadmap.md", "docs/project-skills.md", "catalog/README.md",
}


def main():
    for path in sorted(REQUIRED):
        require(regular(ROOT / path), f"Missing or unsafe required file: {path}")
    version, profiles, skills = read_catalog(ROOT)
    require(CORE <= skills.keys(), f"Missing core skills: {sorted(CORE - skills.keys())}")
    required_profiles = {"core", "web", "game", "music"}
    require(required_profiles <= profiles.keys(), f"Missing profiles: {sorted(required_profiles - profiles.keys())}")

    scenario_path = ROOT / "tests" / "skill-scenarios.tsv"
    outcomes = set()
    with scenario_path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        require(reader.fieldnames == ["skill", "should_trigger", "prompt", "evidence"], "Invalid scenario header")
        for row in reader:
            name, trigger = row["skill"], row["should_trigger"]
            require(name in skills and trigger in {"true", "false"} and None not in row
                    and all(row[field] and row[field].strip() for field in ("prompt", "evidence")),
                    f"Malformed scenario on line {reader.line_num}")
            outcomes.add((name, trigger))
    require(all((name, trigger) in outcomes for name in skills for trigger in ("true", "false")),
            "Missing a positive or negative scenario for a skill")

    docs = {path: (ROOT / path).read_bytes() for path in REQUIRED if path.endswith(".md")}
    docs.update({path.relative_to(ROOT).as_posix(): b""
                 for folder in ("scripts", "profiles", "skills", "tests", "catalog")
                 for path in (ROOT / folder).rglob("*") if regular(path) and "__pycache__" not in path.parts
                 and path.relative_to(ROOT).as_posix() not in docs})
    check_links(docs, "repository")
    print(f"Valid distribution {version}: {len(skills)} skills, {len(profiles)} profiles.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
