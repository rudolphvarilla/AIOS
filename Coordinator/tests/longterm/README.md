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
