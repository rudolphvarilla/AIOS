# Current Phase

## Active phase
**Phase 5 — Memory and long-running task state**

## Current goal
Establish safe, deterministic memory and task-state foundations. Stems 5.1.1 and 5.1.2 are implemented and locally verified; review remaining memory-foundation gaps before moving to retrieval intelligence or durable task-state work.

## Phase 5 milestones
1. **5.1 — Memory foundation:** storage contracts, persistence, validation, lifecycle, isolated sandbox storage, and deletion.
2. **5.2 — Memory intelligence:** retrieval relevance/recency/importance, memory-layer integration, and source attribution.
3. **5.3 — Durable task state:** persisted job identity/status/results, failure handling, recovery, and deterministic regression tests.
4. **5.4 — Caching:** explicit cache boundaries, expiration, invalidation, and clean-state tests.
5. **5.5 — Integration and verification:** Coordinator integration, regression/recovery tests, documentation, and full verification.

## Completed Stem — 5.1.1

- Injected storage into `LongTermMemoryManager` and `LongTermRetrieval`.
- Added deletion by memory ID.
- Added assertion-based tests using synthetic fixtures and isolated pytest `tmp_path` storage.
- Added `memory_sandbox` and `memory_regression` markers and test documentation.
- **Verification:** focused suite **6 passed in 0.25s** (exit 0); full Coordinator suite **84 passed, 3 subtests passed in 3.03s** (exit 0), executed locally through the project virtual environment.

## Completed Stem — 5.1.2: Persistence validation

- Defined and enforced the JSON memory record contract.
- Validated document structure, required fields, field types, enum values, and optional-field defaults.
- Added explicit `MemoryStorageError` behavior for malformed/corrupt storage and invalid save input.
- Validation failures do not silently replace invalid data with an empty collection; invalid save inputs are rejected before the existing file is opened for writing.
- Added isolated regression tests for accepted/rejected cases and confirmed application storage is not used.
- **Local Windows verification:** focused long-term suite **12 passed in 0.24s**; full Coordinator suite **90 passed, 3 subtests passed in 2.34s**; both exit code 0.

## Next Stem — 5.1.3: Memory-foundation follow-up

Review the current storage/lifecycle implementation and tests, identify the next concrete risk, and define a narrow test-first scope. Do not add speculative abstractions or broaden the production API without evidence.

## Previous Stem — 5.1.1
- Inject storage into `LongTermMemoryManager` and `LongTermRetrieval`.
- Add deletion by memory ID.
- Replace print-only long-term memory demonstrations with assertion-based pytest tests.
- Add selectable pytest markers and document isolated test invocation.
- Use pytest `tmp_path` so each test receives a unique temporary store that is automatically removed at teardown.
- Use synthetic fixture tokens and assert retrieved ID, stored payload, and `TEST_FIXTURE` provenance.
- Do not introduce production-wide memory clearing or reset behavior.

## Acceptance criteria
- Focused memory tests pass without reading or writing the default application memory file.
- Cold-start tests prove an empty isolated store returns no seeded fixture.
- Warm-start tests prove only explicitly seeded fixture IDs and payloads are retrieved.
- Delete-by-ID removes only the requested fixture and leaves other entries intact.
- Test selection works by marker and individual pytest node ID.
- Full Coordinator suite remains green after focused tests pass.
- Real application memory remains unchanged by all sandbox tests.
- Coordinator remains an orchestrator; storage and lifecycle logic stay in their modules.

## Verification status
**Stems 5.1.1 and 5.1.2 verified locally on Windows.** Stem 5.1.1: focused **6 passed in 0.25s**; full suite **84 passed, 3 subtests passed in 3.03s**. Stem 5.1.2: focused **12 passed in 0.24s**; full suite **90 passed, 3 subtests passed in 2.34s**. All commands exited 0; no failures were reported.

## Architecture boundaries
- Start with local JSON storage and explicit contracts.
- Qdrant is deferred until measured retrieval requirements justify it.
- Graphify is excluded unless separately approved.
- AnythingLLM remains outside Phase 5 implementation scope.
- Scheduler work remains controlled and sequential; no unrestricted autonomous execution.
