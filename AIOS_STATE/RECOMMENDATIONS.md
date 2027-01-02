# Collaborator Recommendations & Future-Phase Notifications

This file is the tracked **Recommendation Notification** log between GitHub
collaborators and `main_user`.

## Rules
1. Collaborators may submit code PRs **only for the active phase** listed in
   `AIOS_STATE/CURRENT_PHASE.md`.
2. When a collaborator discovers a fix, tool, skill, or architecture that
   supersedes `main_user`'s recent progress—or prepares code for an upcoming
   phase—they must **not** overwrite `main_user`'s code directly.
3. Instead, they append an entry below (paired with staged code under
   `future_proposals/phase-X/` if applicable) and open a recommendation PR.
4. Only `main_user` updates `Status` (`ACCEPTED`, `ADAPTED_AND_INTEGRATED`,
   `INTEGRATED`, `DEFERRED`, `ANTIQUATED`, or `REJECTED`).
5. Once `future_proposals/phase-X/` items are reviewed at the start of Phase X,
   the staged files are deleted from `future_proposals/phase-X/` to avoid
   duplicate code in the repository.

## Entry Template

```markdown
### REC-YYYY-MM-DD-01 — Short Title
- **Collaborator:** <github-handle>
- **Date:** YYYY-MM-DD
- **Target Phase:** phase-4 (or phase-5 / phase-6 / active)
- **Superseded Area:** <file/branch/stem affected, or "none">
- **Proposal Path:** `future_proposals/phase-X/...` (or `none`)
- **Status:** PENDING_MAIN_USER_REVIEW (or STAGED_FOR_PHASE_X)
- **Summary:** Why this helps, what variables/contracts may need updating later, and evidence/trade-offs.
```

---

## Active Recommendations

### REC-2027-01-02-01 — Phase 5.2.1: Deterministic retrieval relevance contract
- **Collaborator:** Claude (AI assistant), for rudolphvarilla
- **Date:** 2027-01-02
- **Target Phase:** phase-5, stem 5.2.1
- **Superseded Area:** none; refined and adapted during implementation
- **Proposal Path:** none
- **Status:** ADAPTED_AND_INTEGRATED
- **Base commit:** `033024a` on `phase-5-memory-task-state`
- **Summary:** Retrieval matching, limits, ordering, source attribution, and
  isolated regression coverage were implemented. The existing `LongTermBlock`
  was used for prompt integration; recency is a deterministic secondary sort
  criterion, while access-count mutation, confidence/reason generation, and
  broader CJK tokenization remain deferred.
