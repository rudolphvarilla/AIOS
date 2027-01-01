# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
Complete and locally verify the isolated long-term memory storage/lifecycle baseline, then harden persistence validation before adding retrieval intelligence or durable task state.

## Stem
**5.1.2 — Long-term memory persistence validation (next Stem)**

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

### Next Stem — 5.1.2: Persistence validation

Inspect the existing memory JSON schema and define explicit behavior for malformed JSON, invalid record shapes, missing/invalid fields, enum values, and save-time invalid entries. Preserve the original file on rejected input; do not silently convert corruption into an empty memory store. Add isolated tests before implementation.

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
Begin Stem 5.1.2 by reviewing the memory persistence contract and existing call sites, then implement and test deterministic validation/error behavior. Do not modify the user's real memory file during tests.
