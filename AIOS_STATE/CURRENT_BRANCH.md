# Current Branch / Stem

## Branch
`phase-3.5-collaborator-onboarding`

## Parent
Branched off `origin/main` (`cd964d5`) and open for PR review targeting `main`.

## Purpose
Establish **Phase 3.5 — Adding Collaborators**: collaborator handoff guide,
strict active-phase lock, Recommendation Notifications, `future_proposals/`
staging + phase-start cleanup rule, and `owner` vs. `collaborator`
`UserProfile` isolation.

## Current status
- Added `COLLABORATOR_HANDOFF.md`, `AIOS_STATE/RECOMMENDATIONS.md`, and
  `future_proposals/` (`phase-4/`, `phase-5/`, `phase-6/`).
- Extended `UserProfile` & `UserManager` with `role` (`owner` ->
  `user_profile.json`, `collaborator` -> `collaborator_profile.json`) and
  blocked collaborator access to `user_profile.json`.
- Added `core/system/recommendations.py`, `/recommendations` command, and boot
  notification when `PENDING_MAIN_USER_REVIEW` or `STAGED_FOR_*` entries exist.
- Updated `AIOS_HANDOFF.md`, `AIOS_STATE/`, and `Gemini.md`.
- Focused tests (`tests/user/test_user_awareness.py`,
  `tests/system/test_recommendations.py`): **10 passed** (2.99s).
- Full Coordinator suite: **70 passed, 3 subtests passed** (5.07s).
- `local_agent` unit tests: **2 passed** (0.002s).
- Live `local_agent` regression (`R1`, `R2`, `R3`) on 2026-12-17: **3/3 exited 0
  in 108.33s total** (`R1`: 34.92s, `R2`: 54.91s, `R3`: 18.50s; empty `stderr`).
  Audit note: `R1` hit a pre-existing `DecisionEngine` unordered-set iteration
  race (`context.domains` visited `"time"` `search=False` before `"weather"`
  `search=True`).

## Test gates
- Focused Phase 3.5 tests: 10 passed.
- Full Coordinator suite: 70 passed, 3 subtests passed.
- `local_agent` unit tests: 2 passed.
- Live standard regression (`local_agent\run_agent.bat regression`): 3/3 exited 0
  (`108.33s` total; pre-existing `R1` domain-set order bug logged for follow-up).

## Boundaries
- Collaborators may only submit active code PRs for the current phase in
  `AIOS_STATE/CURRENT_PHASE.md`.
- Superseding ideas go into `AIOS_STATE/RECOMMENDATIONS.md`; future-phase code
  goes into `future_proposals/phase-X/` and is deleted after phase-start review.
- `Coordinator/data/user_profile.json` and `collaborator_profile.json` remain
  untracked under `Coordinator/data/`.
