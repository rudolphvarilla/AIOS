# AIOS Collaborator Handoff Guide

Welcome to **AIOS (Artificial Intelligence Operating System)**. This guide is for GitHub collaborators helping `main_user` (`rudolphvarilla`) improve AIOS safely and linearly.

---

## 1. Before You Write Any Code
1. Always sync from GitHub (`origin`, the Single Source of Truth):
   ```bat
   git fetch origin
   ```
2. Read in order:
   - `AIOS_STATE/CURRENT_PHASE.md` — **the ONLY active phase open for code PRs**
   - `AIOS_STATE/PROJECT_ROADMAP.md` — full phase sequence and boundaries
   - `AIOS_STATE/RECOMMENDATIONS.md` — active recommendation notifications
   - `PROGRESS_LOG.md` & `AIOS_HANDOFF.md` — recent merged work and conventions
3. Create a focused branch off `origin/main` and open a Pull Request for `main_user` review. **Never push or merge directly into `main`.**

---

## 2. Strict Governance Rules

### A. Current-Phase Lock (Linear Progress Rule)
- **Collaborators may submit active `Coordinator/` code PRs ONLY for the current phase listed in `AIOS_STATE/CURRENT_PHASE.md`.**
- Do **not** jump ahead into upcoming phases or rewrite/overwrite `main_user`'s in-flight work across phases.

### B. Recommendation Notification Protocol (If You Have a Superseding Idea)
If `main_user` is several steps ahead and you discover an idea, refactor, skill, or architecture that **improves upon or antiquates `main_user`'s code**:
1. **Do NOT overwrite or discard `main_user`'s code.**
2. Append a structured entry to `AIOS_STATE/RECOMMENDATIONS.md` with `Status: PENDING_MAIN_USER_REVIEW` and open a lightweight recommendation PR (touching only `AIOS_STATE/RECOMMENDATIONS.md`, plus `future_proposals/` if applicable, so it never conflicts with `main_user`'s active branch).
3. `Coordinator` surfaces pending recommendations at startup and via `/recommendations` so `main_user` can `ACCEPT`, `DEFER`, or `REJECT` them cleanly.

### C. Future-Phase Code Staging (`future_proposals/`)
If you wrote strong prototype code intended for an **upcoming phase** (e.g., Phase 4, Phase 5, or Phase 6):
1. Place it under `future_proposals/phase-<N>/` (strictly **outside `Coordinator/`** so runtime imports and `pytest` stay clean).
2. Add a matching `STAGED_FOR_PHASE_<N>` entry in `AIOS_STATE/RECOMMENDATIONS.md` noting assumptions and variables that may need updating later.
3. **Mandatory Phase-Start Re-Inspection & Cleanup:** When `main_user` starts Phase `<N>`, all files in `future_proposals/phase-<N>/` are inspected (integrated/adapted if useful, or marked `ANTIQUATED`) and then **deleted** from `future_proposals/phase-<N>/` so duplicate or stale code never accumulates.

---

## 3. Collaborator `UserProfile` & Privacy Separation
- `main_user`'s personal `Coordinator/data/user_profile.json` is gitignored (`Coordinator/.gitignore` → `data/`) and strictly inaccessible to collaborators.
- When running AIOS locally as a collaborator, isolate your session onto your own **collaborator `UserProfile`**:
  - Set `AIOS_PROFILE_ROLE=collaborator` in your shell before running `Coordinator/coordinator.py` (or pass `UserManager(role="collaborator")`).
  - AIOS initializes `UserProfile.for_collaborator()` and stores your learned preferences in `Coordinator/data/collaborator_profile.json` (also gitignored), becoming your own `UserProfile` as you converse.
  - `role="collaborator"` is explicitly blocked at code level from reading or writing `user_profile.json`.
  - Never commit any files under `Coordinator/data/`.

---

## 4. Where Collaborators Add High Value
Within the active phase (or via `AIOS_STATE/RECOMMENDATIONS.md` / `future_proposals/`):
- **Bug fixes & root-cause patches** paired with focused unit tests in `Coordinator/tests/`.
- **New tools & integrations** following the modular `Coordinator/core/tools/` (`ToolConfig` / `ToolManager`) pattern.
- **New skills, domains & routing rules** in `Coordinator/core/keywords/`, `Coordinator/core/decision/rules.py`, and `Coordinator/core/routing/` without hardcoding special cases in `Coordinator/coordinator.py`.

---

## 5. Required Verification Gate Before Opening a PR
Run all commands from the locations below and include the exact pass counts in your PR description:

```bat
cd C:\AIOS\Coordinator
.venv\Scripts\python.exe -m pytest -q

cd C:\AIOS
Coordinator\.venv\Scripts\python.exe -B -m unittest discover -s local_agent\tests -v
local_agent\run_agent.bat regression
```
