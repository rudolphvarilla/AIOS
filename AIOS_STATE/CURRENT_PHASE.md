# Current Phase

## Active phase
**Phase 5 — Memory and long-running task state**

## Current goal
Establish safe, deterministic memory and task-state foundations. The first Stem isolates long-term memory regression tests from normal application memory, proves retrieval of deliberately seeded synthetic facts with provenance, and provides scoped deletion.

## Phase 5 milestones
1. **5.1 — Memory foundation:** storage contracts, persistence, validation, lifecycle, isolated sandbox storage, and deletion.
2. **5.2 — Memory intelligence:** retrieval relevance/recency/importance, memory-layer integration, and source attribution.
3. **5.3 — Durable task state:** persisted job identity/status/results, failure handling, recovery, and deterministic regression tests.
4. **5.4 — Caching:** explicit cache boundaries, expiration, invalidation, and clean-state tests.
5. **5.5 — Integration and verification:** Coordinator integration, regression/recovery tests, documentation, and full verification.

## Current Stem — 5.1.1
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
**Not yet run.** GitHub branch edits are present, but no local Windows pytest execution has been performed in this environment. Do not report the tests as passing until the local runner returns evidence.

## Architecture boundaries
- Start with local JSON storage and explicit contracts.
- Qdrant is deferred until measured retrieval requirements justify it.
- Graphify is excluded unless separately approved.
- AnythingLLM remains outside Phase 5 implementation scope.
- Scheduler work remains controlled and sequential; no unrestricted autonomous execution.
