# Current Branch / Stem

## Branch
`main` (Phase 3.2.1v2 and Phase 3.2.2 stacked PRs merged)

## Parent
`origin/main` is the clean baseline after merging PRs `#13`, `#12`, `#14`, and
`#11` in stacked order.

## Purpose
Synchronized `main` baseline following completion of Phase 3.2.1v2 (`local_agent`
regression runner) and Phase 3.2.2 (factual-geography routing, 5WH-purpose
validation, and registry-driven `qwen2.5:1.5b` final-response selection).

## Current status
- Stacked PRs merged cleanly into `main`:
  - PR `#13`: `phase-3.2.2-model-generation-latency` -> `phase-3.2.2-5wh-purpose-validation`
  - PR `#12`: `phase-3.2.2-5wh-purpose-validation` -> `phase-3.2.2-routing-factual-geography`
  - PR `#14`: `phase-3.2.2-routing-factual-geography` -> `phase-3.2.1v2-local-agent`
  - PR `#11`: `phase-3.2.1v2-local-agent` -> `main`
- Post-merge verification on `main`:
  - Full Coordinator suite: **60 passed, 3 subtests passed** (2.54s).
  - `local_agent` unit tests: **2 passed** (0.001s).
  - Prior live `R1`/`R2`/`R3` regression on the merged tip: **3/3 passed in
    176.84s** (`R1`: 85.05s, `R2`: 70.69s, `R3`: 21.10s; empty `stderr`).

## Test gates
- Full Coordinator suite on `main`: 60 passed, 3 subtests passed.
- `local_agent` unit tests on `main`: 2 passed.
- Live standard regression (`local_agent\run_agent.bat regression`): 3/3 passed.

## Boundaries
- Keep Coordinator as coordinator; local-agent owns process driving and result
  capture only.
- Start the User Awareness Layer (`core/user/`) on a fresh branch off
  `origin/main`.
- Keep the earlier Windows `cp1252` console-encoding note separate unless it
  reproduces.
