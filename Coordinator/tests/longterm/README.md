# Long-Term Memory Regression Tests

These tests are deterministic storage/retrieval contract tests. They use
synthetic fixture tokens and pytest's per-test `tmp_path`; they do not use the
default application memory file.

## Run the isolated memory suite

From `C:\\AIOS\\Coordinator`:

```powershell
pytest -q tests/longterm -m "memory_sandbox and memory_regression"
```

Run one case by node ID:

```powershell
pytest -q tests/longterm/test_retrieval.py::test_retrieval_returns_only_explicitly_seeded_fixture_and_source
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
validate the complete in-memory collection before opening the destination file.
A failed load or validation must not silently return an empty collection or
rewrite the original file.

Tests must continue using per-test `tmp_path` storage. Never use the real
application memory file to test corruption, migration, or rejection behavior.
