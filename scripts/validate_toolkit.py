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

from sync_skill_resources import digest, expected_resources, inventory, orphaned_resources, owners

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def load_json(path: Path, errors: list[str]):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            errors.append(f"JSON manifest must be an object: {path}")
            return None
        return value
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
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    manifest = load_json(root / "plugin.json", errors)
    overlays = {
        path: load_json(root / path, errors)
        for path in (".codex-plugin/plugin.json", ".claude-plugin/plugin.json")
    }

    if manifest is not None:
        if manifest.get("name") != "project-engineering-toolkit":
            errors.append("plugin.json name must be 'project-engineering-toolkit'")
        version = manifest.get("version")
        if not isinstance(version, str) or not SEMVER_RE.match(version):
            errors.append(f"plugin.json has invalid semantic version: {version!r}")
    else:
        version = None

    for path, overlay in overlays.items():
        if overlay is None:
            continue
        if overlay.get("name") != "project-engineering-toolkit":
            errors.append(f"{path} name must be 'project-engineering-toolkit'")
        overlay_version = overlay.get("version")
        if not isinstance(overlay_version, str) or not SEMVER_RE.match(overlay_version):
            errors.append(f"{path} has invalid semantic version: {overlay_version!r}")
        if version and overlay.get("version") != version:
            errors.append(
                "Manifest version mismatch: plugin.json="
                f"{version!r}, {path}={overlay.get('version')!r}"
            )

    changelog_path = root / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8") if changelog_path.is_file() else ""
    if not changelog:
        errors.append("Missing or empty CHANGELOG.md")
    elif isinstance(version, str) and not re.search(rf"^## {re.escape(version)}(?:\s|$)", changelog, re.M):
        errors.append(f"CHANGELOG.md has no entry for current version: {version}")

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

    # Workflow references reuse the existing skills; no workflow manifest/schema.
    workflow_path = root / "workflows" / "new-feature.md"
    contract_path = root / "docs" / "IMPLEMENTATION-TASK-CONTRACT.md"
    bug_workflow_path = root / "workflows" / "bug-fix.md"
    orchestration_path = root / "docs" / "IMPLEMENTATION-ORCHESTRATION.md"
    if not workflow_path.is_file():
        errors.append("Missing workflow: workflows/new-feature.md")
    else:
        workflow = workflow_path.read_text(encoding="utf-8")
        for state in (
            "IDEA", "REQUIREMENTS_READY", "PLANNED", "APPROVED",
            "IMPLEMENTING", "IMPLEMENTED", "TESTED", "REVIEWED", "COMPLETE",
        ):
            if not re.search(rf"\b{state}\b", workflow):
                errors.append(f"New Feature Workflow missing lifecycle state: {state}")
        for name in (
            "find-project-process", "create-implementation-plan",
            "execute-implementation-task", "feature-regression-review",
            "refresh-process-documentation", "document-current-process",
        ):
            if name not in skill_names:
                errors.append(f"New Feature Workflow requires missing skill: {name}")
            if name not in workflow:
                errors.append(f"New Feature Workflow missing skill handoff: {name}")
        for label, document in (("README.md", readme), ("EVALS.md", evals)):
            if "New Feature Workflow" not in document:
                errors.append(f"{label} does not mention New Feature Workflow")
    if not contract_path.is_file():
        errors.append("Missing implementation task handoff contract")

    if not bug_workflow_path.is_file():
        errors.append("Missing workflow: workflows/bug-fix.md")
    else:
        bug_workflow = bug_workflow_path.read_text(encoding="utf-8")
        for state in (
            "REPORTED", "TRIAGED", "REPRODUCED", "ROOT_CAUSE_CONFIRMED",
            "FIX_PLANNED", "FIX_APPROVED", "IMPLEMENTING", "IMPLEMENTED",
            "VERIFIED", "REGRESSION_REVIEWED", "COMPLETE",
        ):
            if not re.search(rf"\b{state}\b", bug_workflow):
                errors.append(f"Bug Fix Workflow missing lifecycle state: {state}")
        for name in (
            "find-project-process", "debug-root-cause",
            "create-implementation-plan", "execute-implementation-task",
            "feature-regression-review", "refresh-process-documentation",
        ):
            if name not in skill_names:
                errors.append(f"Bug Fix Workflow requires missing skill: {name}")
            if name not in bug_workflow:
                errors.append(f"Bug Fix Workflow missing skill handoff: {name}")
        for label, document in (("README.md", readme), ("EVALS.md", evals)):
            if "Bug Fix Workflow" not in document:
                errors.append(f"{label} does not mention Bug Fix Workflow")
    if not orchestration_path.is_file():
        errors.append("Missing shared implementation orchestration reference")
    for path in (workflow_path, bug_workflow_path):
        if path.is_file() and "IMPLEMENTATION-ORCHESTRATION.md" not in path.read_text(encoding="utf-8"):
            errors.append(f"Workflow does not reference shared orchestration: {path.name}")

    # Check local links on the new surface, including the optional plan extension.
    for document_path in (
        workflow_path, bug_workflow_path, contract_path, orchestration_path,
        skills_dir / "execute-implementation-task" / "SKILL.md",
        skills_dir / "create-implementation-plan" / "SKILL.md",
    ):
        if not document_path.is_file():
            continue
        document = document_path.read_text(encoding="utf-8")
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document):
            if "://" in link or link.startswith("#"):
                continue
            target = link.split("#", 1)[0]
            if not (document_path.parent / target).is_file():
                errors.append(f"Broken local link in {document_path.relative_to(root)}: {link}")

    # Every installable folder must retain its own resources and local links.
    try:
        resources = expected_resources(root)
        for path, expected in resources.items():
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                errors.append(f"Stale skill resource: {path.relative_to(root)}; run scripts/sync_skill_resources.py")
        recorded = inventory(root)
        ownership = owners(root)
        if set(recorded) != set(ownership):
            errors.append("Resource inventory differs from mappings; review with --record-inventory")
        for name, owner in ownership.items():
            entry = recorded.get(name, {})
            path = root / name
            if any(entry.get(k) != v for k, v in owner.items()) or entry.get("sha256") != digest(resources[path]):
                errors.append(f"Stale resource inventory entry: {name}")
        for path in orphaned_resources(root, resources):
            errors.append(f"Orphan generated resource: {path.relative_to(root)}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Cannot validate standalone skill resources: {exc}")
    skill_folders = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    for folder in skill_folders:
        for document_path in folder.rglob("*.md"):
            for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document_path.read_text(encoding="utf-8")):
                if "://" in link or link.startswith("#"):
                    continue
                target = (document_path.parent / link.split("#", 1)[0]).resolve()
                if not target.is_relative_to(folder.resolve()) or not target.is_file():
                    errors.append(f"Nonportable or broken skill link in {document_path.relative_to(root)}: {link}")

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
