# Long-Term Memory Regression Tests

These tests are deterministic storage/retrieval contract tests. They use
synthetic fixture tokens and pytest's per-test `tmp_path`; they do not use the
default application memory file.

## Run the isolated memory suite

From `C:\\AIOS\\Coordinator`:

```powershell
.venv\\Scripts\\python.exe -m pytest -q tests/longterm -m "memory_sandbox and memory_regression"
```

Run one case by node ID:

```powershell
.venv\\Scripts\\python.exe -m pytest -q tests/longterm/test_retrieval.py::test_retrieval_returns_only_explicitly_seeded_fixture_and_source
```

## Isolation and cleanup contract

- Every test constructs storage with a path under its own `tmp_path`.
- pytest removes that temporary directory after the test, including on normal
  teardown.
- Tests seed unique synthetic identifiers and assert the stored ID, payload,
  and `source="TEST_FIXTURE"`; they do not ask the language model questions it
  may already know.
- Memory deletion is exercised by ID through the manager/storage interface.
- Never replace an isolated path with `data/longterm_memory.json` in a test.
- Do not add a broad clear/reset operation to the production memory manager.
  Sandbox cleanup must remain scoped to pytest's temporary directory.

## Persistence validation contract (Stem 5.1.2)

The storage layer accepts a top-level JSON list. Each record requires
`id`, `timestamp`, `title`, `summary`, `category`, and `importance`.
Optional fields retain backward-compatible defaults: `keywords=[]`,
`source="USER"`, `last_accessed=""`, and `access_count=0`.

Invalid JSON, non-list document roots, missing required fields, invalid enum
values, and invalid field types raise `MemoryStorageError`. Save operations
validate the complete in-memory collection before writing. A failed load or
validation must not silently return an empty collection or rewrite the
original file.

## Identity and atomic persistence contract (Stem 5.1.3; locally verified)

- Every memory ID must be unique within one persisted collection.
- Duplicate IDs are rejected on load and save; append cannot silently create a
  second record with an existing ID.
- Save serializes and validates the full collection before touching the
  destination.
- A replacement document is written to a temporary file in the destination
  directory, flushed, synchronized, and installed with `os.replace`.
- If temporary writing or final replacement fails, the prior destination must
  remain unchanged and the temporary file must be cleaned up where possible.
- These guarantees are scoped to a single storage operation; concurrent
  writers are not yet coordinated.

Tests must continue using per-test `tmp_path` storage. Never use the real
application memory file to test corruption, migration, or rejection behavior.

## Lifecycle update contract (Stem 5.1.4; locally verified)

- `update(memory)` replaces only an existing record with the same stable ID.
- Updating a record must not change its ID or modify unrelated records.
- Update candidates are validated before storage is read or written.
- A missing ID returns `False`; it must not append a new record or rewrite the file.
- `LongTermMemoryManager.update()` delegates through its injected storage backend.
- Update writes continue to use the validated, atomic save path.

## Deterministic retrieval relevance contract (Stem 5.2.1; locally verified)

- Query, title, summary, and keyword matching is case-insensitive and trims
  edge punctuation while preserving internal hyphens and apostrophes.
- Title and summary use whole-word matching; CJK query terms retain substring
  matching; multi-word keywords must occur consecutively in the query.
- Empty or punctuation-only queries return no results. Limits must be
  non-negative integers and zero returns no results.
- Existing relevance and importance weights are preserved. Results sort by
  score, then recency, then stable memory ID; invalid timestamps use the
  oldest fallback.
- Retrieval is read-only: it does not update access fields or rewrite storage.
- The long-term prompt block renders at most five memories and preserves ID,
  title, summary, and source attribution.

The 5.2.1 tests remain isolated under pytest `tmp_path` and never target the
real application memory file.


Stem 5.1.4 local Windows verification on synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`:
- Focused long-term suite: **21 passed in 1.32s**, exit code 0.
- Full Coordinator suite: **99 passed, 3 subtests passed in 5.99s**, exit code 0.
- Both runs used separate project-local pytest basetemp directories and disabled pytest's cache provider.
