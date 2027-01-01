# Current Phase

## Active phase
**Phase 5 — Memory and long-running task state**

## Current goal
Complete the deterministic memory foundation (5.1) before beginning memory intelligence (5.2). Stems 5.1.1–5.1.3 have passed local Windows test gates. Stem 5.1.4 adds identity-preserving update semantics and must pass focused and full-suite verification.

## Phase 5 milestones
1. **5.1 — Memory foundation:** storage contracts, persistence, validation, identity, create/read/update/delete lifecycle, isolated sandbox storage, and failure-safe writes.
2. **5.2 — Memory intelligence:** retrieval relevance, recency and importance; memory-layer integration; source attribution; deterministic retrieval behavior.
3. **5.3 — Durable task state:** persisted job identity/status/results, failure handling, recovery, and deterministic regression tests.
4. **5.4 — Caching:** explicit cache boundaries, expiration, invalidation, and clean-state tests.
5. **5.5 — Integration and verification:** Coordinator integration, regression/recovery tests, documentation, and full verification.

## Completed Stem — 5.1.1: Isolated storage and lifecycle baseline
- Injected storage into manager and retrieval; added delete-by-ID.
- Focused: **6 passed in 0.25s**; full: **84 passed, 3 subtests passed in 3.03s**; both exit 0.

## Completed Stem — 5.1.2: Persistence validation
- Added `MemoryStorageError`, JSON document/record validation, enum and optional-field checks, and backward-compatible defaults.
- Focused: **12 passed in 0.24s**; full: **90 passed, 3 subtests passed in 2.34s**; both exit 0.

## Completed Stem — 5.1.3: Unique identity and atomic persistence
- Enforced unique IDs on load/save and prevented duplicate append.
- Used same-directory temporary writes, flush, `fsync`, and atomic `os.replace`; replacement failure preserves the previous file.
- Focused: **16 passed in 0.94s**; full: **94 passed, 3 subtests passed in 11.57s**; both exit 0 (local Windows results supplied by the user).

## Active Stem — 5.1.4: Memory lifecycle consistency
- Added storage update-by-ID and manager delegation through injected storage.
- Update candidates are validated before storage access; existing identity is retained; missing IDs return `False` without inserting or rewriting.
- Added isolated tests for update success, preservation of unrelated records, provenance, injected backend use, and missing targets.
- **Verification pending:** run focused long-term tests and the full Coordinator suite on the local Windows virtual environment.

## 5.1 exit criteria
- Create, read, update, and delete have deterministic contracts.
- Identity and provenance survive lifecycle operations.
- Missing-target operations do not silently create or corrupt records.
- Invalid/unreadable storage produces explicit errors; failed writes preserve valid prior data.
- Focused isolated regression suite and full Coordinator suite pass.

## Architecture boundaries
- Begin with local JSON storage; defer Qdrant until measured retrieval requirements justify it.
- Graphify requires separate approval; AnythingLLM is outside Phase 5 implementation scope.
- Scheduler execution remains controlled and sequential.
