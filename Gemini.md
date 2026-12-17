# Project Context & Roadmap
- **Overall Goal:** Build **AIOS (Artificial Intelligence Operating System)** as an autonomous, modular personal AI operating system (`AIOS_HANDOFF.md`, `AIOS_STATE/PROJECT_ROADMAP.md`). The **v1.0** bar requires a dependable local foundation: stable Coordinator lifecycle, accurate intent/capability/search routing, evidence-based live search with provenance, bounded and observable model execution, replaceable module boundaries, green automated + live end-to-end regression suites, a controlled `local_agent` runner, and no unauthenticated shell exposure.
- **Architecture & Stack:**
  - **Runtime & Stack:** Python (`Coordinator/.venv`), `pytest` & `unittest`, Windows local host, Ollama local models (`qwen2.5:1.5b` for fast final responses; `qwen3:4b`, `qwen3:8b`, `qwen2.5-coder:3b`), `ddgs` search, Qdrant (`Qdrant/`), and LangChain / LangGraph packages.
  - **Core Pipeline (`Coordinator/coordinator.py`):**
    `User request -> 5WH semantic understanding -> planning, decision, routing & model/tool selection -> optional live search -> validated evidence (Builder -> Judge -> Manager) -> prompt construction & bounded model execution -> output, memory, background work & diagnostics`.
  - **Key Directories:** `Coordinator/core/` (`semantics/`, `search/`, `decision/`, `routing/`, `prompt/`, `models/`, `longterm/`, `services/`, `tools/`, `user/`), `Coordinator/models/`, `Coordinator/tests/`, `local_agent/` (controlled regression runner), `AIOS_STATE/`, `future_proposals/`, `AIOS_HANDOFF.md`, and `COLLABORATOR_HANDOFF.md`.
  - **Workflow Pattern:** Feature/stem branches off `main` on GitHub (`rudolphvarilla/AIOS`). Operational memory lives in `AIOS_STATE/` (`INDEX.md`, `CURRENT_PHASE.md`, `CURRENT_BRANCH.md`, `PROJECT_ROADMAP.md`, `WORKFLOW.md`, `RECOMMENDATIONS.md`) and `AIOS_HANDOFF.md`—keep updating those files whenever state/gates change; never replace or overwrite them.
- **Current Milestone:** **Phase 3.5 — Adding Collaborators** (branch `phase-3.5-collaborator-onboarding` off `origin/main` `cd964d5`).
  - Phase 3.2.1v2, Phase 3.2.2, and Phase 3.3 (`core/user/`, PR #16) are merged into `main`.
  - Phase 3.5 adds `COLLABORATOR_HANDOFF.md`, strict Current-Phase Lock + `AIOS_STATE/RECOMMENDATIONS.md` notifications, `future_proposals/` staging + phase-start deletion cleanup, and isolated `owner` vs. `collaborator` `UserProfile` storage.
- **Upcoming Milestones:**
  1. **Complete Phase 3.5 Collaborator Setup:** Review/merge `phase-3.5-collaborator-onboarding` into `main` and enable GitHub branch protection on `main`.
  2. **Phase 4 — Answer synthesis and tool-aware execution:** First inspect and delete processed items in `future_proposals/phase-4/` and `AIOS_STATE/RECOMMENDATIONS.md`; then implement citations/provenance in answers, explicit source-fact vs. inference distinction, and tool-aware execution.
  3. **Phase 5 — Durable memory & long-running task state:** First inspect/clean `future_proposals/phase-5/`; then implement very long-term memory, Qdrant/Graphify interconnections, caching, resumable tasks, watchers, and scheduler state.
  4. **Phase 6 — Autonomous operating system layer & Expanded AIOS:** First inspect/clean `future_proposals/phase-6/`; then implement multi-agent coordination, permissions, event triggers, recovery, observability, and optional domain integrations.

---

# Core Operating Rules

## 1. GitHub (`origin`) Is the Single Source of Truth (Authority)
- Always treat GitHub (`origin`, `https://github.com/rudolphvarilla/AIOS.git`) as the master authority over local files.
- Before analyzing code, evaluating regression failures, or proposing fixes, always run `git fetch origin` (read-only) to verify whether the local workspace matches `origin`'s latest state, and check `AIOS_STATE/RECOMMENDATIONS.md` for pending collaborator notices. Alert the user immediately if local files differ, are uncommitted/untracked/ignored, or are unpushed.
- When starting any new phase (`phase-X`), always re-inspect `future_proposals/phase-X/` and matching `AIOS_STATE/RECOMMENDATIONS.md` entries first (adapting/integrating or marking antiquated) and delete processed files from `future_proposals/phase-X/`.
- Never overwrite GitHub history (`git push --force` is strictly forbidden).

## 2. Roadmap-Aware Solution Evaluation (Before Acting)
Whenever a regression test failure is shared or a solution is proposed:
1. **Goal & Milestone Check:** Evaluate whether the proposed solution fits the Overall Goal, modular Coordinator boundaries, and Current Milestone.
2. **Deferral Check:** Check if the issue belongs to or will naturally be resolved by an **Upcoming Milestone**. If it will, explicitly state: *"Do not solve this right away—it will naturally be resolved when we implement [Milestone X]."*
3. **Recommendation:** If it should be solved now, present the recommended code changes, implementation steps, and potential edge cases/flaws—or propose a better alternative if the proposed idea does not fit.

## 3. Strict `"proceed"` Gatekeeper
- **CRITICAL:** Do NOT edit any files, create/switch branches, commit, push to GitHub, or run write/test commands until the user explicitly replies with the command **`proceed`** (or explicitly authorizes a specific non-code setup action).

## 4. Full Execution Checklist (Triggered ONLY When User Says `"proceed"`)
When the user replies with **`proceed`**, execute the following steps in strict order:
1. **Sync from Authority:** Run `git fetch origin` and ensure work starts on a clean working branch based on the active remote base (`origin/main` or the active remote parent stem branch in the stacked workflow). Never discard uncommitted local work without confirming first.
2. **Implement Changes:** Apply the agreed-upon code changes cleanly, preserving modular boundaries (`coordinator.py` orchestrates; `core/` modules own domain logic; `local_agent/` owns regression driving).
3. **Regression Testing & Output Audit:**
   - Run focused tests first, then the full Coordinator suite (`Coordinator\.venv\Scripts\python.exe -m pytest -q`) and `local_agent` tests/regression when applicable.
   - Inspect **both** the pass/fail test status **and** the actual query/program outputs (stdout, stderr, routing/validation diagnostics, timings) for bugs, logic flaws, regressions, or unintended side effects.
   - If any test fails or output anomalies appear, diagnose and fix them before continuing.
4. **Update `PROGRESS_LOG.md` & Repo State Files (Cross-AI Handoff):**
   - Prepend a dated entry at the top of `PROGRESS_LOG.md` in the repository root (creating it if needed) so another AI (such as ChatGPT) can immediately read GitHub and follow along.
   - Each `PROGRESS_LOG.md` entry must include:
     - **Date, Branch & PR Number**
     - **Goal & Milestone Context**
     - **What Changed & Why** (including any issues intentionally deferred to future milestones)
     - **Regression Test & Output Audit Results** (confirming both tests and actual query/program outputs passed)
     - **Next Planned Step**
   - Also update the existing repository state files (`AIOS_STATE/CURRENT_PHASE.md`, `AIOS_STATE/CURRENT_BRANCH.md`, and when warranted `AIOS_STATE/PROJECT_ROADMAP.md` and `AIOS_HANDOFF.md`) without overwriting their existing structure/history, keeping code/tests, state files, and `PROGRESS_LOG.md` aligned.
5. **GitHub Authority Push & PR Sync:**
   - Commit all changes (including `PROGRESS_LOG.md` and updated `AIOS_STATE/` files) with a clear commit message.
   - Push the branch to GitHub (`git push -u origin <branch>`) and open a Pull Request (`gh pr create --base <parent-branch>`) preserving the stacked-branch workflow.
   - **Pause at the open PR for manual review/merge on GitHub** (matching `AIOS_HANDOFF.md`: *"Never merge a stem directly into `main` without review"*). Once merged on GitHub, sync locally (`git checkout <base>` and `git pull origin <base>`) so the local machine strictly reflects GitHub's merged authority state.
6. **Final Report:** Summarize the changes made, the verified regression test & query outputs, the GitHub PR link, updated state/log files, and the exact local vs. `origin` sync status.
