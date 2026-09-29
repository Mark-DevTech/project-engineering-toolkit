#!/usr/bin/env python3
"""Structural validator for Project Engineering Toolkit source trees.

Uses only the Python standard library. This checks package structure and
cross-file maintenance invariants; it does not prove semantic correctness or
skill activation quality.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"Missing required file: {path}")
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {path}: {exc}")
    return None


def parse_frontmatter(path: Path, errors: list[str]):
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append(f"Missing SKILL.md: {path}")
        return None, None
    match = FRONTMATTER_RE.match(text)
    if not match:
        errors.append(f"Missing YAML frontmatter in {path}")
        return None, None
    name = None
    description = None
    for line in match.group(1).splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip('"\'')
        elif line.startswith("description:"):
            description = line.split(":", 1)[1].strip().strip('"\'')
    if not name:
        errors.append(f"Missing frontmatter name in {path}")
    if not description:
        errors.append(f"Missing frontmatter description in {path}")
    return name, description


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    manifest = load_json(root / "plugin.json", errors)
    overlay = load_json(root / ".codex-plugin" / "plugin.json", errors)

    if manifest:
        if manifest.get("name") != "project-engineering-toolkit":
            errors.append("plugin.json name must be 'project-engineering-toolkit'")
        version = manifest.get("version")
        if not isinstance(version, str) or not SEMVER_RE.match(version):
            errors.append(f"plugin.json has invalid semantic version: {version!r}")
    else:
        version = None

    if overlay:
        if overlay.get("name") != "project-engineering-toolkit":
            errors.append(".codex-plugin/plugin.json name must be 'project-engineering-toolkit'")
        if version and overlay.get("version") != version:
            errors.append(
                "Manifest version mismatch: plugin.json="
                f"{version!r}, .codex-plugin/plugin.json={overlay.get('version')!r}"
            )

    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        errors.append(f"Missing skills directory: {skills_dir}")
        skill_names: list[str] = []
    else:
        skill_names = []
        seen: set[str] = set()
        for folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            name, description = parse_frontmatter(folder / "SKILL.md", errors)
            if not name:
                continue
            if not NAME_RE.match(name):
                errors.append(f"Invalid skill name {name!r} in {folder / 'SKILL.md'}")
            if folder.name != name:
                errors.append(
                    f"Skill folder/name mismatch: folder={folder.name!r}, frontmatter={name!r}"
                )
            if name in seen:
                errors.append(f"Duplicate skill name: {name}")
            seen.add(name)
            skill_names.append(name)
            if description and len(description) < 25:
                warnings.append(f"Very short activation description for skill: {name}")

    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").exists() else ""
    evals = (root / "EVALS.md").read_text(encoding="utf-8") if (root / "EVALS.md").exists() else ""
    if not readme:
        errors.append("Missing or empty README.md")
    if not evals:
        errors.append("Missing or empty EVALS.md")

    for name in skill_names:
        if name not in readme:
            warnings.append(f"README.md does not mention skill: {name}")
        if name not in evals:
            warnings.append(f"EVALS.md does not mention skill: {name}")

    required_maintenance = {
        "add-toolkit-skill",
        "update-toolkit-skill",
        "remove-toolkit-skill",
    }
    missing_maintenance = required_maintenance.difference(skill_names)
    if missing_maintenance:
        errors.append(
            "Missing core maintenance skill(s): " + ", ".join(sorted(missing_maintenance))
        )

    print(f"Toolkit root: {root}")
    print(f"Skills found: {len(skill_names)}")
    if version:
        print(f"Version: {version}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        print(f"Validation failed with {len(errors)} error(s) and {len(warnings)} warning(s).")
        return 1
    print(f"Validation passed with {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
