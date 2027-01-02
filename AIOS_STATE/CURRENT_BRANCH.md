# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
The deterministic 5.1 memory foundation is complete and Stem 5.2.1 is implemented and locally verified. Review the remaining 5.2 intelligence scope before beginning another stem.

## Active Stem
**5.2.1 — Deterministic retrieval relevance and attribution (complete)**

### Scope review
- Retrieval matching, limits, ordering, recency fallback, and source-attributed prompt rendering are implemented.
- Remaining 5.2 work must be separately scoped; do not invent ranking weights or broaden into Qdrant/Graphify.
- Keep all further memory tests deterministic and isolated under pytest `tmp_path`.

### Status
- 5.1.1–5.1.4 and 5.2.1 are complete and locally verified. Recency/access mutation, confidence/reason generation, and broader integration remain deferred.

### Test gates
1. Focused: `.venv\\Scripts\\python.exe -m pytest -q -p no:cacheprovider --basetemp <unique-project-temp> tests/longterm -m "memory_sandbox and memory_regression"`
2. Full: `.venv\\Scripts\\python.exe -m pytest -q -p no:cacheprovider --basetemp <unique-project-temp>`
3. Both gates passed on the Phase 5.2.1 stem; both used separate directories beneath `Coordinator/.aios-test-tmp/`.

4. Live R1–R3 regression passed 3/3 with `PYTHONIOENCODING=utf-8`; the default cp1252 environment reproduced the known Unicode console failure in R1.

## Completed Stem — 5.1.4: Memory lifecycle consistency
- Added storage and manager update-by-existing-ID; candidates are validated before storage access, stable identity and unrelated records are preserved, and missing IDs return `False` without rewriting storage.
- Focused suite: **21 passed in 1.32s**; full Coordinator suite: **99 passed, 3 subtests passed in 5.99s**; both exit code 0 on synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`.

## Completed Stem — 5.1.3: Unique memory identity and atomic persistence
- Duplicate IDs are rejected during load and save; append cannot create duplicate identities.
- Save validates/serializes before writing and uses a same-directory temporary file, flush, `fsync`, and `os.replace`.
- A failed replacement preserves the previous document and cleans up the temporary file where possible.
- Focused suite: **16 passed in 0.94s**; full Coordinator suite: **94 passed, 3 subtests passed in 11.57s**; both exit code 0 (local Windows results supplied by the user).

## Completed Stem — 5.1.2: Persistence validation
- Added `MemoryStorageError`, document/record validation, enum and optional-field checks, and legacy defaults.
- Focused suite: **12 passed in 0.24s**; full Coordinator suite: **90 passed, 3 subtests passed in 2.34s**; both exit code 0.

## Completed Stem — 5.1.1: Isolated long-term memory storage and lifecycle
- Added injected storage, manager-level deletion, isolated fixtures, and selectable regression markers.
- Focused suite: **6 passed in 0.25s**; full Coordinator suite: **84 passed, 3 subtests passed in 3.03s**; both exit code 0.

## Rules / safety boundaries
- Never point a sandbox test at `Coordinator/data/longterm_memory.json`.
- Do not add a broad clear/reset method to the production memory manager.
- pytest `tmp_path` owns sandbox cleanup.
- Preserve unrelated local changes and untracked SpannerCG files.
- Do not merge without explicit authorization.

## Completed Stem — 5.2.1: Deterministic retrieval relevance and attribution
- Focused suite: **40 passed in 1.48s**; full Coordinator suite: **118 passed, 3 subtests passed in 6.96s**; both exit code 0.
- Retrieval never writes to storage or mutates access fields; source attribution is retained through `LongTermBlock`.
