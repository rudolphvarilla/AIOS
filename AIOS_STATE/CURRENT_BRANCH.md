# Current Branch / Stem

## Branch
`phase-3.2.2-model-generation-latency`

## Parent
This focused latency stem starts from `phase-3.2.2-5wh-purpose-validation`
(`0c5381c`, PR #12) and must remain separate from `main` until the stacked PR
chain is reviewed and merged.

## Purpose
Eliminate downstream model-generation timeouts in `R1` and corrected `R2`
after validated search evidence acceptance, using replaceable registry-driven
model dispatch rather than raising timeouts.

## Current status
- `core/models/registry.py` and `core/models/manager.py` now route `GENERAL`
  final responses to a `final_response=True` model (`qwen2.5:1.5b`) while
  retaining `qwen3:4b`, `qwen3:8b`, and `qwen2.5-coder:3b` in the registry.
- `core/executor.py` replaces hard-coded model imports/branches with
  registry-driven `generate_response(state)` via `LOCAL_MODELS`.
- `Coordinator/.gitignore` now ignores weight file extensions (`*.gguf`,
  `*.bin`, `*.safetensors`) instead of `models/`, allowing `core/models/`,
  `models/`, and `tests/models/` to be tracked in Git.
- Focused tests (`tests/test_executor.py`, `tests/models/test_model_manager.py`)
  passed: 4 passed, 3 subtests passed.
- Full Coordinator suite passed: 60 passed, 3 subtests passed.
- `local_agent` unit tests passed: 2 passed.
- Full live `local_agent` regression (`R1`, `R2`, `R3`) passed 3/3 in 176.84s
  total (`R1`: 85.05s, `R2`: 70.69s, `R3`: 21.10s) with empty `stderr`.

## Test gates
- Focused executor & model-manager tests: 4 passed, 3 subtests passed.
- Full Coordinator suite: 60 passed, 3 subtests passed.
- `local_agent` unit tests: 2 passed.
- Live standard regression (`local_agent\run_agent.bat regression`): 3/3 passed
  (`R1` 85.05s, `R2` 70.69s, `R3` 21.10s; total 176.84s).

## Boundaries
- Keep Coordinator as coordinator; local-agent owns process driving and result
  capture only.
- Do not merge this Stem into `main` directly; target
  `phase-3.2.2-5wh-purpose-validation` to preserve the stacked-branch workflow.
- Begin the User Awareness Layer (`core/user/`) only after the Phase 3.2.2
  stacked PRs are reviewed and merged. Keep the earlier Windows `cp1252`
  console-encoding note separate unless it reproduces.
