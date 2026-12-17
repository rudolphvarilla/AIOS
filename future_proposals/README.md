# Future Proposals Staging (`future_proposals/`)

This directory holds **collaborator-contributed prototype code intended for upcoming phases** (`phase-4/`, `phase-5/`, `phase-6/`, etc.) when `main_user` is still completing an earlier phase.

## Why This Exists
- Collaborators can only merge active code changes into `Coordinator/` for the **current active phase** in `AIOS_STATE/CURRENT_PHASE.md`.
- If a collaborator writes strong code meant for a future phase (e.g., Phase 6), it can be staged cleanly here instead of being rejected or mixed prematurely into `Coordinator/`.
- Keeping `future_proposals/` **outside `Coordinator/`** prevents accidental runtime imports or `pytest` discovery pollution.

## Mandatory Phase-Start Re-Inspection & Cleanup Rule
When `main_user` begins **Phase X** (for example, `phase-4`, `phase-5`, or `phase-6`):
1. **Inspect first:** Review every file in `future_proposals/phase-X/` alongside its matching entry in `AIOS_STATE/RECOMMENDATIONS.md` before writing new phase code.
2. **Decide fate:**
   - **Already antiquated:** Mark `Status: ANTIQUATED` in `AIOS_STATE/RECOMMENDATIONS.md`.
   - **Useful / needs adaptation:** Update variable names, imports, state contracts, and tests, and integrate cleanly into `Coordinator/` (`Status: ADAPTED_AND_INTEGRATED` or `INTEGRATED`).
3. **Delete staged files:** Remove the processed code from `future_proposals/phase-X/` (leaving only `.gitkeep` if needed) so duplicate or stale code never remains in the repository.
