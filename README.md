# Project Engineering Toolkit

Version 0.8.2 aligns process discovery with metadata validation, resolves nested overviews and qualifies verification evidence. For ordinary legacy lookups use `python scripts/discover_process_docs.py <repo-root> <relative-doc-root> --query "<terms>" --limit 5 --compact`. See [process retrieval](docs/PROCESS-RETRIEVAL.md) for authority rules, migration and index replacement.

A ChatGPT/Codex plugin with reusable engineering skills and explicitly selected workflows that adapt to the repository currently being worked on.

The plugin separates **engineering methodology** from **project-specific governance**:

- Skills define *how to work*: plan, debug, document, refresh, and validate.
- Workflows define stage order, gates, skill ownership, and evidence handoffs.
- The repository defines *how work must be done here*: guardrails, workflows, documentation rules, capabilities, related repositories, and process knowledge.

## Included skills

| Skill | Purpose |
|---|---|
| `brainstorm-solution` | Resolve material design decisions or explicitly requested brainstorming. |
| `create-implementation-plan` | Produce a repository-grounded executor plan without implementing it. |
| `execute-implementation-task` | Execute one assigned task/group from an approved plan with bounded scope and task-local verification. |
| `feature-regression-review` | Review proposed or implemented changes for evidence-backed regression risks across documented processes. |
| `debug-root-cause` | Investigate a bug from evidence to a confirmed root cause before fixes. |
| `find-project-process` | Locate existing process/workflow documentation from the project process index. |
| `document-current-process` | Document an existing application process and register it in the process index. |
| `refresh-process-documentation` | Refresh an existing process document against current source with minimal rescanning. |
| `initialize-project-profile` | Create a standard `.ai/` project profile for a new repository. |
| `validate-project-profile` | Check a project profile and process library for structural problems. |
| `add-toolkit-skill` | Add a narrowly scoped reusable skill to the toolkit source with activation tests and versioning. |
| `update-toolkit-skill` | Update an existing toolkit skill while preserving activation and compatibility contracts. |
| `remove-toolkit-skill` | Safely remove an explicitly named toolkit skill and clean up dependencies and references. |

The plugin intentionally does **not** include an always-on router skill. Skills have narrow descriptions so routine coding requests do not automatically trigger a large methodology.

Use Light, Standard or Full execution according to risk. Reuse validated context and checks while their scope remains current. Clear requirements can proceed without brainstorming. See [project context](docs/PROJECT-CONTEXT.md) and [verification guidance](docs/ENGINEERING-VERIFICATION.md).

## Included workflows

Open/reference [New Feature Workflow](workflows/new-feature.md) to orchestrate requirements, process retrieval, planning, bounded implementation, integration, verification, regression review and conditional documentation updates. It resumes from existing lifecycle evidence and stops at the requested scope; planning and review requests do not authorize implementation or fixes.

The workflow is a Markdown reference, not a new plugin registration mechanism. A project's configured feature workflow (default `.ai/workflows/feature.md`) can reference it and add project-specific checks and gates. Both manifests retain the existing skill-discovery architecture. No shared instruction resolver or dedicated testing skill is introduced; the workflow follows current context discovery and project testing policy until those capabilities exist.

The parent groups approved STEP-* tasks and chooses sequential or safe parallel execution. Executors use `execute-implementation-task` and the [task handoff contract](docs/IMPLEMENTATION-TASK-CONTRACT.md). Optional dependency/write-set fields in planning support scheduling without imposing a new plan schema.

Open/reference [Bug Fix Workflow](workflows/bug-fix.md) for triage, root-cause evidence, proportional fix planning, bounded execution, original-failure verification, targeted regression checks/review and documentation impact. Investigation and review requests remain read-only; an unresolved cause prevents implementation. Projects specialize it through their configured bug workflow (default `.ai/workflows/bug.md`).

Both workflows use [shared implementation orchestration](docs/IMPLEMENTATION-ORCHESTRATION.md) for grouping, agent cost/safety, dispatch and parent integration. Bug packets add root-cause and broken-invariant evidence to the existing task contract. No new debugging, execution or testing skill is introduced.

## Toolkit maintenance skills

The three maintenance skills operate on the **Project Engineering Toolkit source itself**, not on application code or a project's `.ai/` profile:

- `add-toolkit-skill` creates a new skill only after checking for overlap and defining narrow activation boundaries.
- `update-toolkit-skill` modifies one existing skill and treats activation cases as regressions to preserve unless intentionally changed.
- `remove-toolkit-skill` requires an explicitly named target and performs a dependency/reference scan before deletion.

All three use `docs/TOOLKIT-SKILL-MAINTENANCE.md` and can run `scripts/validate_toolkit.py` for deterministic structural checks. They do not commit, push, publish, update a marketplace, or replace an installed plugin unless the user separately requests that action.

## Repository contract

New projects should use:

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
        ├── index.json
        └── <process-id>/
            ├── process.json
            ├── README.md
            └── optional layer documents
```

`AGENTS.md` and more-specific repository instructions remain authoritative. The `.ai/` profile supplements them and gives the plugin deterministic places to look for project context.

## Project-resolution precedence

Skills use this precedence unless higher-level runtime instructions say otherwise:

1. Current explicit user request.
2. Applicable `AGENTS.md`, `AGENTS.override.md`, and nested repository instructions.
3. `.ai/project.json` and referenced project guardrails.
4. Applicable `.ai/workflows/*.md` files.
5. `.ai/documentation.md` and relevant `.ai/skills.md` overrides.
6. The activated plugin skill's generic methodology.
7. Generic defaults.

## Retrieve before rediscovering

Planning and debugging skills first inspect the process index and related process documents. Process documentation is treated as a **navigation map, not absolute truth**: relevant paths and symbols are revalidated against the current repository before conclusions are made. Source scanning is then limited to unresolved or changed boundaries.

## Process metadata

For Markdown-only libraries, preview candidates with `python scripts/discover_process_docs.py <repo-root> <relative-doc-root>`. Discovery is read-only and produces unverified proposals. See the [legacy example](examples/legacy-project/README.md) and [migration guidance](docs/LEGACY-PROJECT-MIGRATION.md).

Each process folder contains a machine-readable `process.json`. Example:

```json
{
  "schema_version": 1,
  "id": "order-checkout",
  "title": "Order Checkout",
  "status": "current",
  "aliases": ["checkout", "place order"],
  "domains": ["orders"],
  "roles": ["customer"],
  "layers": ["frontend", "backend", "database"],
  "keywords": ["checkout", "order", "payment"],
  "entry_points": ["src/pages/checkout.tsx"],
  "related_processes": ["payment-capture"],
  "sources": [
    {"path": "src/pages/checkout.tsx", "symbols": ["CheckoutPage"]}
  ],
  "documents": {
    "overview": "README.md"
  },
  "last_verified": {
    "commit": "abc1234",
    "date": "2026-09-29"
  }
}
```

Use `path + symbol` as the stable source identity. Line numbers can be navigation hints but should not be the authoritative reference.

## Local installation

The package includes a portable root `plugin.json`, a compatibility `.codex-plugin/plugin.json`, and `.claude-plugin/plugin.json`. All three versions stay synchronized with the current changelog entry.

For standalone installation, copy the entire `skills/<skill-name>/` folder into the host's skill directory. Its local references, scripts and assets travel with it; no parent toolkit tree is required for project-facing skills. Toolkit maintenance skills need the maintained source checkout as their editing target. Explicit plugin workflows require the full toolkit tree. See [host adapters and distribution](docs/HOST-ADAPTERS.md).

Maintainers update canonical shared docs/scripts, run `python scripts/sync_skill_resources.py`, then `python scripts/validate_toolkit.py .`. Validation checks standalone resource synchronization and skill-local links. Run `python -m unittest discover -s tests` for regression tests, including isolated skill-folder checks.

Use `python scripts/sync_skill_resources.py --check` for a read-only drift check. Resource ownership lives in `scripts/skill_resources.json`. Adaptive decision prompts and saved-response grading are documented in [evaluation guidance](evals/README.md).

For a local marketplace, copy the plugin under a marketplace root and add an entry equivalent to `examples/marketplace.json`. The marketplace `source.path` must be relative to the marketplace root and start with `./`.

## Suggested first-time workflow

1. Install the plugin locally.
2. In a project, invoke `initialize-project-profile` and review the proposed `.ai/` files before allowing writes.
3. Populate project guardrails and workflows.
4. Use `document-current-process` on the most important existing flows.
5. Use `validate-project-profile`.
6. Test `debug-root-cause` and `create-implementation-plan` on representative issues.

## Design principles

- Retrieve before rediscovering.
- Validate before trusting documentation.
- Load only the workflow references relevant to the current task.
- Keep project rules in the repository, not hard-coded into generic skills.
- No fixes before root-cause evidence.
- Planning is not implementation authorization.
- Prefer exact paths and symbols over broad repository scans.
- Treat tool/command/database approvals as project policy, not assumptions.
- Treat toolkit maintenance as versioned source changes with activation regression tests.
