---
name: initialize-project-profile
description: Initialize or propose a reusable `.ai/` project profile when the user explicitly asks to set up, bootstrap, configure, or onboard a repository for the Project Engineering Toolkit. Do not create profile files during ordinary coding tasks.
---

# Initialize Project Profile

Create a repository-owned profile so generic engineering skills can discover project identity, guardrails, workflows, documentation policy, capabilities, related repositories, and process knowledge.

## Rules

- Inspect before proposing profile content.
- Read existing `AGENTS.md`, contribution docs, CI, manifests, and existing AI configuration.
- Do not infer organizational approval rules merely from code. Label proposed rules as candidates unless documented or explicitly confirmed by the user.
- Do not overwrite existing `.ai/` files without explicit approval.
- Creating profile files is a repository mutation; follow governing approval rules.

## Profile structure

```text
.ai/
├── project.json
├── guardrails.md
├── documentation.md
├── skills.md
├── workflows/
│   ├── feature.md
│   ├── bug.md
│   ├── testing.md
│   ├── database.md
│   ├── review.md
│   ├── refactor.md
│   ├── deployment.md
│   └── multi-repository.md
└── knowledge/
    └── processes/
        └── index.json
```

## project.json

Populate only evidence-backed fields. Use null/empty values for unknowns instead of guessing.

Recommended fields:
- `schema_version`
- `project_id`
- `project_name`
- `profile_version`
- `description`
- `stack`
- `capabilities`
- `paths.guardrails`
- `paths.documentation`
- `paths.skill_overrides`
- `paths.workflow_dir`
- `paths.process_library_root`
- `paths.process_index`
- `related_repositories`

## Workflow

1. Inspect repository identity and technology stack.
2. Identify existing documented governance and existing AI/project documentation.
3. Propose the profile with three categories: **confirmed**, **candidate requiring confirmation**, and **unknown**.
4. Ask the user to confirm project-specific guardrails that cannot be established safely from repository evidence.
5. Present the exact files to create/update.
6. After approval, create the structure using templates/assets or `scripts/scaffold_profile.py`.
7. Run `validate-project-profile` after creation when command policy permits.
8. Recommend documenting only the most important current processes first; do not scan the entire repository to populate the knowledge library during bootstrap.
