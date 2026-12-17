# Shared dependencies

Dispatch and collection both use `src/work.py`. A scheduled worker calls
`src/work.py` to collect completed items. Access depends on the caller's role.
