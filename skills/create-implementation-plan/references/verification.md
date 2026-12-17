<!-- Generated from docs/ENGINEERING-VERIFICATION.md; update the canonical source and run scripts/sync_skill_resources.py. -->

# Proportional Testing and Verification

Reuse verification for unchanged source and environment. For review feedback, check reachability and existing guards before accepting a proposed remedy. Record the evidence and scope decision.

Choose checks from the affected behavior and project policy. Inspect existing test patterns first. For a confirmed defect, prefer a regression test that preserves the failing boundary. Observe the intended failure before fixing when practical and authorized. Use test-first development where it improves confidence.

Run focused checks first. Expand for shared contracts, affected consumers, security, data or integration risk. Respect command, data and environment approvals. Inspect relevant error output on failure and retain material diagnostics.

Distinguish implementation, static inspection, tests executed, observed CI and runtime verification. Record the command or observation, result, environment and covered change identity. A mocked test or build alone cannot verify an untested integration. Mark blocked, skipped and unverified checks with reasons and remaining evidence needed.

Reuse results when the relevant source, environment, scope and assumptions remain valid. Recheck affected evidence after changes. Claim completion only for the behavior supported by the evidence and identify outstanding required checks.
