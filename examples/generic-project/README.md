# Complete Fictional Example: Taskboard

A tiny Python application demonstrating profile -> process index -> current source -> investigation -> approved bounded plan -> original-failure verification. This is teaching/test data, not a deployed product or evidence about a real incident.

Current source contains the corrected task visibility boundary. The investigation includes a faithful executable before-fix predicate; no destructive checkout is needed to reproduce history. Inspect the process document and source, then run from this directory:

```text
python -m unittest discover -s tests -v
```

From toolkit root:

```text
python scripts/resolve_project_context.py examples/generic-project --workflow bug --skill debug-root-cause --target src/tasks.py
python scripts/query_process_index.py examples/generic-project/.ai/knowledge/processes/index.json "list tasks" --limit 3
python skills/validate-project-profile/scripts/validate_project_profile.py examples/generic-project --check-process-sources
python skills/document-current-process/scripts/validate_process_library.py examples/generic-project/.ai/knowledge/processes --repo-root examples/generic-project --check-sources
```

Read `.ai/knowledge/processes/list-tasks/README.md`, `docs/ai/investigations/task-visibility.md` and `docs/ai/plans/task-visibility.md`. Only feature, bug, testing and review workflows are populated because this example has no database, deployment, offline, queue or multi-repository behavior.
