# Current Branch / Stem

## Branch
`phase-3.2.2-routing-factual-geography`

## Parent
This focused routing stem starts from the completed local-agent branch and must
remain separate from `main` until reviewed.

## Purpose
Correct the demonstrated R2 regression: factual travel/geography superlatives
must use source-backed search rather than being handled locally.

## Current status
- `DecisionEngine` now recognizes narrow geographic-superlative cues for the
  conditional `travel` domain and selects search with an explicit reason.
- Focused R2 routing tests passed: 2 passed.
- Full Coordinator suite passed: 55 passed.
- A real R2 Coordinator query selected search, found Mount Apo evidence, and
  exited normally in 60.9 seconds.
- The query still returned a validation failure because 5WH requires evidence
  for generated `why: to identify`; that is a separate validator Stem, not a
  routing failure.

## Test gates
- Focused routing regression: 2 passed.
- Full Coordinator suite: 55 passed.
- Real R2 integration run: search enabled; Mount Apo evidence retrieved; process
  completed normally in 60.9 seconds.

## Boundaries
- Keep Coordinator as coordinator; local-agent owns process driving and result
  capture only.
- Do not merge this Stem into `main` directly.
- Commit and push this successful routing Stem. Start 5WH validation and R1
  generation-latency investigations on separate Stems.
