# Current Branch / Stem

## Branch
`phase-3.2.2-5wh-purpose-validation`

## Parent
This focused validator stem starts from the published factual-geography routing
stem and must remain separate from `main` until reviewed.

## Purpose
Prevent a purpose invented by the 5WH model from becoming a false
source-evidence requirement and triggering search retries.

## Current status
- `FiveWHUnderstanding` now preserves `why` only when the user request contains
  a clear purpose marker; generic model-generated reasons are normalized to
  `none provided` before validation.
- Focused R2 5WH regression tests passed: 7 passed.
- Full Coordinator suite passed: 56 passed.
- A canonical R2 run accepted the Mount Apo search context at 0.93 with no
  missing 5WH slots or retry. It then timed out during downstream generation,
  proving the validator issue is resolved and separate from model latency.

## Test gates
- Focused 5WH regression: 7 passed.
- Full Coordinator suite: 56 passed.
- Canonical R2 integration run: search enabled; validation accepted (0.93);
  model generation timed out at 300 seconds.

## Boundaries
- Keep Coordinator as coordinator; local-agent owns process driving and result
  capture only.
- Do not merge this Stem into `main` directly.
- Commit and push this successful validator Stem. Start model-generation latency
  investigation on a separate Stem. Keep the one observed Windows console
  encoding error separate unless it reproduces.
