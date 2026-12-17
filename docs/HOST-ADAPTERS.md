# Host Adapters and Distribution

Resource ownership is declared in `scripts/skill_resources.json`. Host-specific invocation controls remain optional. Validate portable activation descriptions in each supported host before relying on them.

Portable core: `skills/`, `workflows/`, `docs/` and shared `scripts/`. For plugin installation and the explicit orchestrating workflows, retain the full tree. For standalone skill installation, copy the entire `skills/<skill-name>/` folder, including its `references/`, `scripts/` and `assets/`; copying only SKILL.md omits required resources. Each skill folder is self-contained. Maintenance skills still require a separately identified toolkit source checkout as their editing target. A host maps file reads, commands, approvals, agents and scoped instructions to its capabilities. Without agents, execute bounded groups sequentially.

| Host | Packaging / instructions | Validation boundary |
|---|---|---|
| ChatGPT/Codex plugin | Existing root `plugin.json` plus `.codex-plugin/plugin.json`; preserve skill discovery. Host supplies AGENTS/override/global authority. | Structural validator is separate from runtime activation. |
| Claude Code | `.claude-plugin/plugin.json`; default `skills/` layout. Local source trial: `claude --plugin-dir <toolkit-root>`. Host supplies applicable CLAUDE files/rules and other instructions it loads. | Manifest validation is separate from installation/activation and model evals. |
| Other SKILL.md host | Copy complete individual skill folders, or retain the full tree for workflows; map native instruction/permission conventions. | Standalone resources are structurally tested; runtime activation remains unverified until host-specific checks run. |

Workflows remain explicit Markdown references; no router, hook or dependency is installed. Ask the host to read the applicable `workflows/*.md` from the toolkit. Projects may reference it from configured `.ai/workflows/`.

Shared docs/scripts remain canonical sources. After changing them, run `python scripts/sync_skill_resources.py` to update checked-in skill-local resources, then `python scripts/validate_toolkit.py .`. The synchronizer adapts resource paths and optional plugin navigation for standalone use; validation rejects stale copies and skill links outside their folder. Standalone installations need no synchronizer or toolkit checkout to run project-facing skills.

The context helper inventories repository-local candidates and profile paths only. It cannot recover system instructions, global config, rule applicability or approvals. Do not claim identical AGENTS/CLAUDE precedence.

Sources: [Claude plugin reference](https://code.claude.com/docs/en/plugins-reference), [Claude instruction memory](https://code.claude.com/docs/en/memory), [Codex skills](https://developers.openai.com/codex/skills/). Check installed `codex exec --help` and `claude --help`; local versions may differ. Adapter source does not imply installation, account connection or publication.
