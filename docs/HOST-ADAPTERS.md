# Host Adapters and Distribution

Portable core: `skills/`, `workflows/`, `docs/` and shared `scripts/`. Keep the full tree together: copying one SKILL.md loses shared references. A host maps file reads, commands, approvals, agents and scoped instructions to its capabilities. Without agents, execute bounded groups sequentially.

| Host | Packaging / instructions | Validation boundary |
|---|---|---|
| ChatGPT/Codex plugin | Existing root `plugin.json` plus `.codex-plugin/plugin.json`; preserve skill discovery. Host supplies AGENTS/override/global authority. | Structural validator is separate from runtime activation. |
| Claude Code | `.claude-plugin/plugin.json`; default `skills/` layout. Local source trial: `claude --plugin-dir <toolkit-root>`. Host supplies applicable CLAUDE files/rules and other instructions it loads. | Manifest validation is separate from installation/activation and model evals. |
| Other SKILL.md host | Retain full tree; map native instruction/permission conventions. | Unverified until host-specific checks run. |

Workflows remain explicit Markdown references; no router, hook or dependency is installed. Ask the host to read the applicable `workflows/*.md` from the toolkit. Projects may reference it from configured `.ai/workflows/`.

The context helper inventories repository-local candidates and profile paths only. It cannot recover system instructions, global config, rule applicability or approvals. Do not claim identical AGENTS/CLAUDE precedence.

Sources: [Claude plugin reference](https://code.claude.com/docs/en/plugins-reference), [Claude instruction memory](https://code.claude.com/docs/en/memory), [Codex skills](https://developers.openai.com/codex/skills/). Check installed `codex exec --help` and `claude --help`; local versions may differ. Adapter source does not imply installation, account connection or publication.
