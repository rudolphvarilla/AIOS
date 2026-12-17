# Current Phase

## Active phase
**Phase 3.5 — Adding Collaborators**

## Current goal
Prepare AIOS for safe GitHub collaboration: lock collaborators to the active
phase, isolate collaborator `UserProfile` storage from `main_user`'s private
`user_profile.json`, route superseding ideas through Recommendation Notifications
(`AIOS_STATE/RECOMMENDATIONS.md`), and stage future-phase collaborator code in
`future_proposals/` for phase-start re-inspection and cleanup.

## Acceptance criteria
- Each Stem addresses a real regression finding with focused regression tests.
- The full Coordinator suite remains green.
- Real Coordinator runs verify the changed integration behavior.
- Coordinator retains ownership of development output and execution.

## Verified gate
- Focused local-agent unit tests passed.
- A one-second-per-query smoke regression reported all cases as `timeout` and
  exited normally, proving bounded timeout reporting.
- Existing Coordinator suite passed: 53 tests.
- Full standard live regression completed on 2026-08-12 with a 300-second
  per-query limit: R1 weather timed out after search/evidence acceptance; R2
  mountain timed out and incorrectly skipped search; R3 arithmetic passed.
- R2 routing Stem, `phase-3.2.2-routing-factual-geography`, passed its focused
  tests and 55-test Coordinator suite. A real 90-second R2 run selected search,
  retrieved Mount Apo evidence, and exited in 60.9 seconds.
- R2 5WH-purpose Stem, `phase-3.2.2-5wh-purpose-validation`, passed 7 focused
  tests and the 56-test Coordinator suite. A canonical R2 run normalized an
  invented purpose to `none provided`, accepted search evidence at 0.93 without
  retry, then reached the known downstream model-generation timeout.
- Downstream model-generation latency Stem,
  `phase-3.2.2-model-generation-latency`, passed 4 focused tests (3 subtests)
  and the 60-test Coordinator suite (3 subtests), plus 2 `local_agent` unit
  tests. A full live `R1`/`R2`/`R3` regression on 2026-12-09 passed 3/3 in
  176.84s total (`R1`: 85.05s, `R2`: 70.69s, `R3`: 21.10s) using
  registry-driven `qwen2.5:1.5b` final-response selection, with empty `stderr`.
- Phase 3.3 User Awareness Layer, `phase-3.3-user-awareness`, passed 7 focused
  `test_user_awareness.py` tests and the 67-test Coordinator suite (3
  subtests), plus 2 `local_agent` unit tests. A full live `R1`/`R2`/`R3`
  regression on 2026-12-17 passed 3/3 in 150.22s total (`R1`: 66.39s, `R2`:
  60.28s, `R3`: 23.55s) with `profile: OFF` on the empty base profile and empty
  `stderr`.
- Phase 3.5 Adding Collaborators, `phase-3.5-collaborator-onboarding`, passed 10
  focused tests (`test_user_awareness.py`, `test_recommendations.py`), **70
  passed, 3 subtests passed** in Coordinator `pytest`, and 2 `local_agent` unit
  tests. Live `R1`/`R2`/`R3` exited 0 in `108.33s` (`R1`: 34.92s, `R2`: 54.91s,
  `R3`: 18.50s), surfacing a pre-existing `DecisionEngine` set-order race on
  `R1` (`"time"` before `"weather"` in `context.domains`).

## Current task after the regression gate
Phase 3.5 (`phase-3.5-collaborator-onboarding`) adds `COLLABORATOR_HANDOFF.md`,
`AIOS_STATE/RECOMMENDATIONS.md`, `future_proposals/`, startup/`/recommendations`
notification checks, and strict `owner` vs. `collaborator` `UserProfile`
isolation.

Next steps:
1. Review and merge `phase-3.5-collaborator-onboarding` into `main`.
2. Begin **Phase 4 — Answer synthesis and tool-aware execution** on a clean
   branch off `origin/main` (first re-inspecting and deleting processed items in
   `future_proposals/phase-4/`).
3. Keep the earlier Windows `cp1252` console-encoding error separate; it did not
   reproduce in the 2026-12-09 or 2026-12-17 live regressions.

## Boundaries
- Do not modify `coordinator.py` for local-agent reporting.
- Do not expose a raw shell or remote transport.
- This work is a Phase 3.2.1v2 Stem; it does not alter the Phase 3.1 semantic
  search architecture.
