# Current Phase

## Active phase
**Phase 5 — Memory and long-running task state**

## Current goal
Establish safe, deterministic memory and task-state foundations. Stems 5.1.1 and 5.1.2 are locally verified. Stem 5.1.3 adds unique memory identity and atomic persistence; local verification is pending.

## Phase 5 milestones
1. **5.1 — Memory foundation:** storage contracts, persistence, validation, lifecycle, isolated sandbox storage, and deletion.
2. **5.2 — Memory intelligence:** retrieval relevance/recency/importance, memory-layer integration, and source attribution.
3. **5.3 — Durable task state:** persisted job identity/status/results, failure handling, recovery, and deterministic regression tests.
4. **5.4 — Caching:** explicit cache boundaries, expiration, invalidation, and clean-state tests.
5. **5.5 — Integration and verification:** Coordinator integration, regression/recovery tests, documentation, and full verification.

## Completed Stem — 5.1.1
- Injected storage into the long-term manager and retrieval service; added deletion by ID.
- Added isolated synthetic-fixture tests and selectable pytest markers.
- **Local Windows verification:** focused **6 passed in 0.25s**; full Coordinator suite **84 passed, 3 subtests passed in 3.03s**; both exit 0.

## Completed Stem — 5.1.2: Persistence validation
- Added `MemoryStorageError`, JSON document/record validation, enum and optional-field checks, and backward-compatible defaults.
- Invalid inputs are rejected before the existing file is opened for writing.
- **Local Windows verification:** focused **12 passed in 0.24s**; full Coordinator suite **90 passed, 3 subtests passed in 2.34s**; both exit 0.

## Active Stem — 5.1.3: Unique identity and atomic persistence
- Enforce unique IDs on load/save and prevent duplicate append.
- Write complete serialized content to a same-directory temporary file, flush and fsync it, then atomically replace the destination.
- Preserve the previous document and clean temporary files when replacement fails.
- Added four isolated tests for duplicate save, duplicate load, duplicate append, and simulated replacement failure.
- **Verification pending:** run focused long-term tests and the full Coordinator suite on the local Windows virtual environment before marking complete.

## Architecture boundaries
- Begin with local JSON storage; defer Qdrant until measured retrieval requirements justify it.
- Graphify requires separate approval; AnythingLLM is outside Phase 5 implementation scope.
- Scheduler execution remains controlled and sequential.
