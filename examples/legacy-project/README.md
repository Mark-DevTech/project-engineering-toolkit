# Synthetic legacy documentation example

This fixture has a stale index, one stale structured record, a standalone
Markdown process, a process map and a shared dependency document. It is
intentionally incomplete and must not be treated as verified application
behavior. Preview discovery from the toolkit root.

```text
python scripts/discover_process_docs.py examples/legacy-project claudeDocumentation/Processes --query "dispatch" --limit 5 --compact
python skills/document-current-process/scripts/build_process_index.py examples/legacy-project/claudeDocumentation/Processes --dry-run
```
