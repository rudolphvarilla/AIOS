# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
Complete the long-term memory foundation through deterministic identity validation and failure-safe persistence, then proceed to memory intelligence or durable task state only after the foundation is verified.

## Stem
**5.1.3 — Unique memory identity and atomic persistence**

### Scope
- Enforce unique memory IDs within each stored collection.
- Reject duplicate IDs during load and save; prevent append from creating duplicate identities.
- Replace direct destination writes with same-directory temporary-file writes and atomic `os.replace`.
- Preserve the existing destination when serialization or replacement fails.
- Keep all regression tests isolated under pytest `tmp_path`.

### Implementation status
- `Coordinator/core/longterm/storage.py`: added duplicate-ID validation and atomic replacement using a temporary file in the destination directory, flush, `fsync`, and `os.replace`.
- `Coordinator/tests/longterm/test_storage.py`: added coverage for duplicate IDs on save/load/append and simulated atomic-replacement failure.
- `Coordinator/tests/longterm/README.md`: documented identity and atomic persistence contracts.
- **Local Windows verification: pending.** Do not mark this Stem complete until focused and full Coordinator suites pass.

### Test gates
1. Focused: `.venv\\Scripts\\python.exe -m pytest -q tests/longterm -m "memory_sandbox and memory_regression"`
2. Full: `.venv\\Scripts\\python.exe -m pytest -q`
3. Inspect actual exit codes and ensure all temporary files are cleaned after simulated replacement failure.

## Completed Stem — 5.1.1: Isolated long-term memory storage and lifecycle
- Storage injection is supported by `LongTermMemoryManager` and `LongTermRetrieval`.
- Memory can be deleted by ID through the manager/storage boundary.
- Tests use isolated temporary stores and synthetic fixture data.
- Focused suite: **6 passed in 0.25s**; full Coordinator suite: **84 passed, 3 subtests passed in 3.03s**; both exit code 0.

## Completed Stem — 5.1.2: Persistence validation
- Added `MemoryStorageError` and validation for document shape, required fields, enum values, and optional fields/defaults.
- Validates the full collection before writing.
- Focused suite: **12 passed in 0.24s**; full Coordinator suite: **90 passed, 3 subtests passed in 2.34s**; both exit code 0.

## Rules / safety boundaries
- Never point a sandbox test at `Coordinator/data/longterm_memory.json`.
- Do not add a broad clear/reset method to the production memory manager.
- pytest `tmp_path` owns sandbox cleanup.
- Preserve unrelated local changes and untracked SpannerCG files.
- Do not merge without explicit authorization.
