# AIOS Progress Log (Cross-AI Handoff)

---

## 2026-12-17 — Phase 3.3 User Awareness Layer (`core/user/`)
- **Branch & PR:** `phase-3.3-user-awareness` (branched from `origin/main` at `10890b7`; PR to be opened targeting `main`)
- **Goal & Milestone Context:** Implement the **User Awareness Layer (`core/user/`)** following Phase 3.2.2 stabilization (`AIOS_STATE/CURRENT_PHASE.md`, `AIOS_STATE/PROJECT_ROADMAP.md`), providing a safe empty base `UserProfile` for fresh installs that progressively learns explicit user details and answer-shaping preferences into untracked `Coordinator/data/user_profile.json` to improve answer relevance and token efficiency.
- **What Changed & Why:**
  - `Coordinator/core/user/profile.py` & `Coordinator/core/user/__init__.py`: Added `UserProfile` (`name`, `home_location`, `timezone`, `locale`, `response_style`, `detail_level`, `preferred_format`, `preferences`) defaulting to a safe empty `base` tier (`is_empty() == True`, zero prompt overhead) and rendering compact guidance lines once `personalized`.
  - `Coordinator/core/user/manager.py`: Added `UserManager` loading/saving `Coordinator/data/user_profile.json` (gitignored by `Coordinator/.gitignore`'s `data/` rule so personal data stays untracked), falling back safely on missing/corrupt JSON, and extracting only explicit declarative user statements (`observe_user_input`, ignoring questions, commands, and non-personal queries).
  - `Coordinator/core/system/services.py`, `Coordinator/core/system/boot.py`, `Coordinator/core/state.py`, `Coordinator/coordinator.py`, `Coordinator/core/commands/handler.py`: Registered `user_manager` at boot, attached `state.user_profile`, updated `user_manager` from conversational input, and added `/profile` and `/profile reset` commands.
  - `Coordinator/core/prompt/blocks/profile_block.py` & `Coordinator/core/prompt/planner.py`: Implemented `ProfileBlock` (emitting `""` when empty) and fixed `PromptPlanner.plan()` so `profile` is enabled only when `user_profile` has personalized content (even when `state.plan` is `None`).
  - Added `Coordinator/tests/user/test_user_awareness.py` (7 unit tests); updated `AIOS_STATE/CURRENT_PHASE.md`, `AIOS_STATE/CURRENT_BRANCH.md`, `AIOS_STATE/PROJECT_ROADMAP.md`, and `AIOS_HANDOFF.md`.
  - **Intentionally deferred:** Very long-term memory & Graphify knowledge connections (Phase 5), Phase 4 answer provenance/citations, and Windows `cp1252` console-encoding isolation (did not reproduce).
- **Regression Test & Output Audit Results:**
  - Focused `core/user` tests (`pytest -v tests/user/test_user_awareness.py`): **7 passed** (1.65s).
  - Full Coordinator suite (`pytest -q`): **67 passed, 3 subtests passed** (3.42s).
  - `local_agent` unit tests (`unittest discover -s local_agent\tests -v`): **2 passed** (0.001s).
  - Live `local_agent` regression (`local_agent\run_agent.bat regression`, 300s bound): **3/3 passed in 150.22s total**, `stderr` empty, `profile: OFF` (0 extra tokens on empty base profile), `Coordinator/data/user_profile.json` untouched:
    - `R1` (`current weather in philippines`): passed in `66.39s` (`Use Search: True`, Judge `0.97`, `5WH Score: 1.00`, `qwen2.5:1.5b` generation `31.40s`, summarized live weather sources).
    - `R2` (`tallest mountain in the philippines`): passed in `60.28s` (`Use Search: True`, Judge `0.94`, `5WH Score: 0.93`, `qwen2.5:1.5b` generation `34.06s`, answered Mount Apo at 2,956 m / 9,700 ft).
    - `R3` (`what is 2+2`): passed in `23.55s` (`Use Search: False`, `qwen2.5:1.5b` generation `2.36s`, answered `4`).
- **Next Planned Step:** Review and merge the `phase-3.3-user-awareness` PR into `main`, then begin **Phase 4 — Answer synthesis and tool-aware execution** on a fresh branch off `origin/main`.

---

## 2026-12-09 — Phase 3.2.1v2 & 3.2.2 Stack Merged into `main`
- **Branch & PRs:** `main` (merged stacked PR chain: [PR #13](https://github.com/rudolphvarilla/AIOS/pull/13) -> [PR #12](https://github.com/rudolphvarilla/AIOS/pull/12) -> [PR #14](https://github.com/rudolphvarilla/AIOS/pull/14) -> [PR #11](https://github.com/rudolphvarilla/AIOS/pull/11) into `main`, synced via docs PR)
- **Goal & Milestone Context:** Complete **Phase 3.2.2 — Real execution-path audit and integration** and synchronize `main` (`origin/main`) as the clean baseline before starting the **User Awareness Layer (`core/user/`)**.
- **What Changed & Why:**
  - Merged PR `#13` (`phase-3.2.2-model-generation-latency` -> `phase-3.2.2-5wh-purpose-validation`), PR `#12` (`phase-3.2.2-5wh-purpose-validation` -> `phase-3.2.2-routing-factual-geography`), newly opened PR `#14` (`phase-3.2.2-routing-factual-geography` -> `phase-3.2.1v2-local-agent`), and PR `#11` (`phase-3.2.1v2-local-agent` -> `main`), deleting the 4 merged stem branches.
  - Updated `AIOS_STATE/CURRENT_PHASE.md`, `AIOS_STATE/CURRENT_BRANCH.md`, `AIOS_STATE/PROJECT_ROADMAP.md`, `AIOS_HANDOFF.md`, and `PROGRESS_LOG.md` on `main` to reflect the merged state.
  - **Intentionally deferred:** User Awareness Layer (`core/user/`), Phase 4 provenance/citations, and Windows `cp1252` console-encoding isolation (did not reproduce in the 2026-12-09 live regression).
- **Regression Test & Output Audit Results:**
  - Post-merge `main` Coordinator suite (`pytest -q`): **60 passed, 3 subtests passed** (2.54s).
  - Post-merge `main` `local_agent` unit tests: **2 passed** (0.001s).
  - Live `R1`/`R2`/`R3` regression on the merged code (`2026-12-09`): **3/3 passed in 176.84s** (`R1`: 85.05s, `R2`: 70.69s, `R3`: 21.10s; empty `stderr`).
- **Next Planned Step:** Create a fresh feature branch off `origin/main` to begin the **User Awareness Layer (`core/user/`)**.

---

## 2026-12-09 — Phase 3.2.2 Model-Generation Latency & Registry Dispatch
- **Branch & PR:** `phase-3.2.2-model-generation-latency` (stacked on `phase-3.2.2-5wh-purpose-validation` / PR #12; PR to be opened targeting `phase-3.2.2-5wh-purpose-validation`)
- **Goal & Milestone Context:** Phase 3.2.2 — Real execution-path audit and integration (`AIOS_STATE/CURRENT_PHASE.md`). Resolve shared downstream model-generation timeouts seen in `R1` and corrected `R2` after validated search evidence acceptance without merely raising timeouts.
- **What Changed & Why:**
  - `Coordinator/core/models/registry.py`: Added `final_response: bool = False` and `wrapper: OllamaModel | None = None` to `ModelConfig`, marking `qwen2.5:1.5b` with `final_response=True` while keeping `qwen3:4b`, `qwen3:8b`, and `qwen2.5-coder:3b` registered for richer/coding work.
  - `Coordinator/core/models/manager.py`: Updated `ModelManager.select()` so `capability == "GENERAL"` selects an available `final_response=True` model (`qwen2.5:1.5b`) instead of auto-selecting Qwen 3 (whose default thinking mode caused 300s local timeouts).
  - `Coordinator/core/executor.py`: Replaced hardcoded `qwen3_4b` / `qwen3_8b` / `qwen25coder` dispatch in `execute()` with registry-driven `generate_response(state)` reading `LOCAL_MODELS.get(state.selected_model)`.
  - `Coordinator/.gitignore`: Replaced the unanchored `models/` ignore rule with weight-extension patterns (`*.gguf`, `*.bin`, `*.safetensors`) so `Coordinator/core/models/`, `Coordinator/models/`, and `Coordinator/tests/models/` are version-controlled on GitHub.
  - Added `Coordinator/tests/test_executor.py` and `Coordinator/tests/models/test_model_manager.py`; updated `AIOS_STATE/CURRENT_PHASE.md`, `AIOS_STATE/CURRENT_BRANCH.md`, `AIOS_HANDOFF.md`, and added `Gemini.md` operating rules.
  - **Intentionally deferred:** User Awareness Layer (`core/user/`), Phase 4 answer provenance/citations, and Windows `cp1252` console-encoding isolation (did not reproduce during this run).
- **Regression Test & Output Audit Results:**
  - Focused tests (`tests/test_executor.py`, `tests/models/test_model_manager.py`): **4 passed, 3 subtests passed** (2.81s).
  - Full Coordinator suite (`pytest -q`): **60 passed, 3 subtests passed** (4.01s).
  - `local_agent` unit tests (`unittest discover -s local_agent\tests -v`): **2 passed** (0.002s).
  - Live `local_agent` regression (`local_agent\run_agent.bat regression`, 300s bound): **3/3 passed in 176.84s total**, `stderr` empty:
    - `R1` (`current weather in philippines`): passed in `85.05s`; `Use Search: True`, Judge `1.00`, `5WH Score: 1.00`, `Answerability: 1.00`, `qwen2.5:1.5b` generation `36.07s`; returned live Philippine city temperatures from search snippets.
    - `R2` (`tallest mountain in the philippines`): passed in `70.69s`; `Use Search: True`, Judge `0.90`, `5WH Score: 0.93`, `Answerability: 0.90`, `qwen2.5:1.5b` generation `45.62s`; answered Mount Apo (~2,954 m / 9,692 ft).
    - `R3` (`what is 2+2`): passed in `21.10s`; `Use Search: False`, `qwen2.5:1.5b` generation `2.26s`; answered `4`.
- **Next Planned Step:** Review and merge the stacked Phase 3.2.1v2 / 3.2.2 PR chain (`#11` -> `phase-3.2.2-routing-factual-geography` -> `#12` -> this PR) into `main`, then begin the **User Awareness Layer (`core/user/`)** on a fresh branch from `origin/main`.
