# Behavioral Routing Evals

## Adaptive execution cases

`adaptive-cases.json` defines 24 synthetic cases. Each inherits the root defaults and adds its expected level, skills, evidence, permissions, stopping point, artifacts and verification. Export a decision prompt with `python scripts/evaluate_adaptive.py --prompt-only`. Grade a saved response with `python scripts/evaluate_adaptive.py --responses <file>`. Use `--case <id>` to select a subset.

The grader checks declared levels, skill boundaries, execution choice and stopping point. Review the rationale against each case's evidence, permitted actions and verification manually. This is decision-only evaluation and does not measure actual tool calls, token use, runtime activation or task quality. No model is called by this utility.

Received-feedback assessment permits direct reasoning or a justified `feature-regression-review` activation. The grader checks individual reasons are present. Review their engineering relevance manually. Review-only requests cannot authorize implementation. For a controlled pilot, record actual skill activations and unnecessary activations, model requests, tool calls, repeated reads, agents, discovery bytes, task quality and regression detection. Record input, cached and uncached input, and output tokens only when observable. Mark missing measurements as unobserved and obtain authorization before paid calls.

Schema 2 treats `active` as required, `optional` as permitted with individual `optional_reasons`, and `inactive` as prohibited. Other skills are rejected unless `allow_other_skills` is explicitly enabled. Responses also declare `approval`, `implementation`, `artifacts` and `verification_mode`. These are checked against case expectations. Reason text and the quality of evidence require human review. Schema 1 responses lack required fields and must be reviewed before conversion.

## Local performance evidence

Run `python scripts/benchmark_local.py --documents 129 --limit 5` or use 1200 documents for a larger synthetic library. The utility reports elapsed time, result counts, UTF-8 JSON sizes, metadata reads and warning counts for full and focused discovery. Both modes parse the selected files. Timings depend on the filesystem and machine. Output bytes do not establish token or subscription savings. No model or network is used.

One local Windows run compared the v0.8.0 discovery script at `e7d866c` with v0.8.1 on the same 1,200 synthetic documents. Full baseline output contained 1,200 proposals and 898,487 stdout bytes in 4.917 seconds. Focused output contained 5 proposals and 1,431 bytes in 5.172 seconds. The modes return different amounts of information. This run demonstrates smaller output for focused retrieval and provides no evidence of a processing speedup. Both parse the selected files.

## Optional host evaluation

Obtain authorization for model calls and any associated cost first. Run equivalent synthetic tasks against the baseline and candidate using the same host, model, settings, permissions and repository state. Record actual activated skills, model requests, tool calls, repeated reads, agents, artifacts and task correctness. Record input, cached and uncached input, and output tokens only when the host exposes them. Mark unavailable metrics as unobserved.

Keep structural checks, unit tests, decision routing, actual host activation, end-to-end work and usage benchmarks separate. Compare regression detection and engineering correctness alongside efficiency. Repeat runs when feasible and report variability. Decision fixtures cannot establish runtime activation or usage savings.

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
