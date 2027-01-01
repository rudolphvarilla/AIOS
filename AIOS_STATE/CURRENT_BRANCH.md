# Current Branch / Stem

## Project
**AIOS — Artificial Intelligence Operating System**

## Current Goal
Begin Phase 5 with deterministic, isolated memory regression infrastructure before expanding retrieval intelligence or durable scheduler state.

## Stem
**5.1.1 — Isolated long-term memory storage and lifecycle**

- Branch: `phase-5-memory-task-state`
- Parent: `main` at `7ee320e5f0c23c6db550045f172fd627fe099f75`
- Storage can be injected into the long-term memory manager and retrieval service.
- Memory can be deleted by ID through the manager/storage boundary.
- Long-term memory tests use pytest temporary directories and synthetic fixture data.
- Test selection is available through the `memory_sandbox` and `memory_regression` markers.
- Default application memory path is not used by these tests.
- **Verification status:** changes committed to this branch through GitHub; tests have not yet been executed in the local Windows environment.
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
Sync this branch locally, run the focused isolated memory suite, inspect failures, and only then advance the Stem.
