# Current Branch / Stem

## Branch
`main` (Phase 4 merged)

## Parent
`origin/main` synced after merging `phase-4-answer-synthesis`.

## Purpose
Establish **Phase 4 — Answer synthesis and tool-aware execution**: deterministic
`DecisionEngine` domain ordering, `ToolExecutor` + AST-safe `CalculatorTool` +
`ToolBlock`, and deterministic `AnswerSynthesizer` provenance and grounding.

## Current status
- Fixed `DecisionEngine.decide()` to iterate sorted `context.domains` and
  prioritize `search=True` (`"weather"`) over `search=False` (`"time"`).
- Added `ToolConfig.runner`, `core/tools/calculator.py`,
  `core/tools/executor.py`, and `core/prompt/blocks/tool_block.py`.
- Added `core/synthesis/synthesizer.py` (`AnswerSynthesizer`, `SynthesisResult`)
  wired into `core/executor.py` and `core/output/developer_output.py`.
- Focused Phase 4 tests: **10 passed** (2.41s).
- Full Coordinator suite: **78 passed, 3 subtests passed** (3.90s).
- `local_agent` unit tests: **2 passed** (0.002s).
- Live `local_agent` regression (`R1`, `R2`, `R3`) on 2026-12-28: **3/3 passed
  in 129.89s total** (`R1`: 68.88s with 5 sources, `R2`: 42.72s with 5 sources,
  `R3`: 18.29s clean `4`; empty `stderr`).

## Test gates
- Focused Phase 4 tests: 10 passed.
- Full Coordinator suite: 78 passed, 3 subtests passed.
- `local_agent` unit tests: 2 passed.
- Live standard regression (`local_agent\run_agent.bat regression`): 3/3 passed
  (`129.89s` total).

## Boundaries
- `AnythingLLM`, `Qdrant`, and `Graphify` remain `available=False` for Phase 5.
- Start **Phase 5 — Memory and long-running task state** on a fresh branch off
  `origin/main` after checking `future_proposals/phase-5/` and
  `AIOS_STATE/RECOMMENDATIONS.md`.
