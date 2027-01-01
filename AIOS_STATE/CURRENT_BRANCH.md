# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
Complete the long-term memory foundation with deterministic persistence validation, then proceed to the next evidence-led 5.1 lifecycle/storage Stem before memory intelligence or durable task state.

## Stem
**5.1.3 — Next memory-foundation Stem (scope to be selected after code/test review)**

### Completed Stem — 5.1.1: Isolated long-term memory storage and lifecycle

- Branch: `phase-5-memory-task-state`
- Parent: `main` at `7ee320e5f0c23c6db550045f172fd627fe099f75`
- Storage injection is supported by `LongTermMemoryManager` and `LongTermRetrieval`.
- Memory can be deleted by ID through the manager/storage boundary.
- Long-term memory tests use pytest temporary directories and synthetic fixture data.
- Test selection is available through `memory_sandbox` and `memory_regression` markers.
- The default application memory path is not used by these tests.
- **Local verification passed:** focused suite `6 passed in 0.25s`; complete Coordinator suite `84 passed, 3 subtests passed in 3.03s`; both exit code 0.
- No merge or PR has been performed.

### Completed Stem — 5.1.2: Persistence validation

- Formalized JSON document and memory-record validation in `Coordinator/core/longterm/storage.py`.
- Added `MemoryStorageError` for malformed JSON, invalid top-level structures, invalid records, and invalid save inputs.
- Required fields, enum values, and optional-field types/defaults are validated.
- All entries are validated before a save opens the destination for writing; validation rejection preserves the existing file.
- Added isolated regression coverage for malformed JSON, invalid roots/records, missing fields, invalid enum/optional values, rejected saves, and legacy optional-field defaults.
- **Local Windows verification passed:** focused long-term suite **12 passed in 0.24s**; full Coordinator suite **90 passed, 3 subtests passed in 2.34s**; both exit code 0.
- No failures; no merge or PR has been performed.

### Next Stem — 5.1.3: Memory-foundation follow-up

Review the implemented storage/lifecycle code and remaining test gaps, then select one narrowly scoped Stem based on demonstrated risk. Keep tests isolated with `tmp_path`; do not access the default application memory file. Candidate concerns such as atomic replacement or additional lifecycle edge cases must be justified by inspection before implementation.

- Branch: `phase-5-memory-task-state`
- Parent: `main` at `7ee320e5f0c23c6db550045f172fd627fe099f75`
- Storage can be injected into the long-term memory manager and retrieval service.
- Memory can be deleted by ID through the manager/storage boundary.
- Long-term memory tests use pytest temporary directories and synthetic fixture data.
- Test selection is available through the `memory_sandbox` and `memory_regression` markers.
- Default application memory path is not used by these tests.
- **Verification status:** local Windows execution confirmed both focused and full Coordinator suites pass (results recorded above).
- No merge or PR has been performed.

## Rules / safety boundaries
- Never point a sandbox test at `Coordinator/data/longterm_memory.json`.
- Do not add a broad clear/reset method to the production memory manager.
- pytest `tmp_path` owns sandbox cleanup; temporary fixture files are removed at test teardown.
- Synthetic facts must use unique identifiers and assert ID, payload, and source attribution.
- Avoid exact natural-language LLM answer matching when output wording can vary.
- Do not modify unrelated local files or the user's untracked SpannerCG files.
- Do not merge without explicit authorization.

## Next step
Review the completed 5.1.1–5.1.2 implementation and test coverage to identify the next smallest evidence-backed memory-foundation gap. Do not modify the user's real memory file during tests.
