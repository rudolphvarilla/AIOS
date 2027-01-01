# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
Stem 5.1.4 has passed focused and full local Windows regression gates. The deterministic 5.1 memory foundation is complete; next, review the 5.2 memory-intelligence entry criteria and define its first isolated Stem.

## Active Stem
**5.1.4 — Memory lifecycle consistency**

### Scope
- Add storage-level update-by-existing-ID; do not create a new record when the target ID is absent.
- Expose updates through the manager's injected storage boundary.
- Preserve the existing memory ID and unrelated records during replacement.
- Preserve provenance and other fields supplied by the replacement entry.
- Keep all regression tests isolated under pytest `tmp_path`.

### Implementation status
- `Coordinator/core/longterm/storage.py`: added `update(memory)`, replacing only an existing matching ID and returning `False` for a missing ID.
- `Coordinator/core/longterm/manager.py`: added manager-level delegation to the configured storage backend.
- `Coordinator/tests/longterm/test_storage.py`: added update success, invalid-candidate preservation, and missing-target/no-write coverage.
- `Coordinator/tests/longterm/test_manager.py`: added injected-backend update and missing-target coverage.
- **Local Windows verification: passed on synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`.** Focused long-term suite: **21 passed in 1.32s**; full Coordinator suite: **99 passed, 3 subtests passed in 5.99s**. Both commands completed with exit code 0. Tests ran with pytest cache disabled and separate project-local basetemp directories.

### Test gates
1. Focused: `.venv\\Scripts\\python.exe -m pytest -q -p no:cacheprovider --basetemp <unique-project-temp> tests/longterm -m "memory_sandbox and memory_regression"`
2. Full: `.venv\\Scripts\\python.exe -m pytest -q -p no:cacheprovider --basetemp <unique-project-temp>`
3. Both gates passed on synchronized commit `bcd2b7c`; both used separate directories beneath `Coordinator/.aios-test-tmp/`.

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
