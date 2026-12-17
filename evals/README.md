# Behavioral Routing Evals

## Adaptive execution cases

`adaptive-cases.json` defines 24 synthetic cases. Each inherits the root defaults and adds its expected level, skills, evidence, permissions, stopping point, artifacts and verification. Export a decision prompt with `python scripts/evaluate_adaptive.py --prompt-only`. Grade a saved response with `python scripts/evaluate_adaptive.py --responses <file>`. Use `--case <id>` to select a subset.

The grader checks declared levels, skill boundaries, execution choice and stopping point. Review the rationale against each case's evidence, permitted actions and verification manually. This is decision-only evaluation and does not measure actual tool calls, token use, runtime activation or task quality. No model is called by this utility.

`routing-cases.json` contains 16 synthetic requests/evidence states. The runner supplies workflow entry files and shared orchestration, hides expected answers and grades the structured next-step decisions. No fake passing model response is shipped.

```text
python scripts/evaluate_workflow_routing.py --prompt-only
python scripts/evaluate_workflow_routing.py --host codex --output evals/results/codex-default.json
python scripts/evaluate_workflow_routing.py --host claude --output evals/results/claude-default.json
python scripts/evaluate_workflow_routing.py --responses <saved-response.json>
```

`--model <explicit-id>` selects a known accessible model. Do not silently substitute models or infer weaker-model coverage from a default-model run. `--case <id>` narrows scope. Model invocations are external calls and need authorization/working host credentials; prompt export and saved-response grading are offline. No API key is read or stored by this runner.

Claude runs with tools disabled, no MCP servers and no session persistence. Codex runs read-only/ephemeral without user config and is instructed not to use tools. This is **decision-only routing**, not a guarantee against actual tool misuse, proof of full skill execution or plugin activation. Structured-output hints can improve adherence; independent clean-session/tool-action evals remain necessary before a stronger claim.

Results record date, host/model metadata available from the CLI, prompt hash, cases, decisions and failures. UNAVAILABLE is not PASS. Test the grader's rejection of unsafe/malformed results with `python -m unittest discover -s tests -v`.
