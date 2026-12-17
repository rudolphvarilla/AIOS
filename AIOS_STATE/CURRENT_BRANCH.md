# Current Branch / Stem

## Branch
`phase-3.3-user-awareness`

## Parent
Branched off `origin/main` (`10890b7`) and open for PR review targeting `main`.

## Purpose
Implement the User Awareness Layer (`Coordinator/core/user/`) with a safe,
empty base `UserProfile` for initial installs and untracked progressive updates
to `Coordinator/data/user_profile.json` that constrain model answers for
relevance and token efficiency.

## Current status
- Added `core/user/profile.py` (`UserProfile` base/personalized model) and
  `core/user/manager.py` (`UserManager` safe JSON load/save, reset, and
  conservative `observe_user_input` extraction).
- Wired `user_manager` into `ServiceRegistry`, `AIOSBoot`, `AIOSState`,
  `coordinator.py`, and `/profile` / `/profile reset` commands in
  `core/commands/handler.py`.
- Implemented `core/prompt/blocks/profile_block.py` and updated
  `core/prompt/planner.py` so `profile` is enabled only when personalized
  profile data exists (0 token overhead on the empty base model).
- Focused user-awareness tests (`tests/user/test_user_awareness.py`): **7 passed**.
- Full Coordinator suite: **67 passed, 3 subtests passed** (3.42s).
- `local_agent` unit tests: **2 passed** (0.001s).
- Full live `local_agent` regression (`R1`, `R2`, `R3`) on 2026-12-17: **3/3
  passed in 150.22s total** (`R1`: 66.39s, `R2`: 60.28s, `R3`: 23.55s; empty
  `stderr`; `profile: OFF` on base install; `user_profile.json` untouched).

## Test gates
- Focused user-awareness tests: 7 passed.
- Full Coordinator suite: 67 passed, 3 subtests passed.
- `local_agent` unit tests: 2 passed.
- Live standard regression (`local_agent\run_agent.bat regression`): 3/3 passed
  (`R1` 66.39s, `R2` 60.28s, `R3` 23.55s; total 150.22s).

## Boundaries
- `Coordinator/data/user_profile.json` must remain untracked via `.gitignore`
  (`data/`) because it stores personal user data and preferences.
- Keep very long-term memory and Graphify connections deferred to Phase 5.
- Review and merge into `main` before starting **Phase 4 — Answer synthesis and
  tool-aware execution**.
