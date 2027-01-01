# AIOS Project Roadmap

## North-star goal

Build AIOS as an autonomous personal AI operating system: one assistant/coordinator that can understand intent, plan work, use specialized capabilities, validate evidence/results, retain useful state, and execute long-running tasks safely and transparently.

The architecture remains modular so models, search providers, tools, memory systems, and execution backends can be replaced without rewriting the coordinator.

## Roadmap

### Phase 1 — Core foundation
**Goal:** establish the executable coordinator and basic request lifecycle.

Representative areas visible in repository history:
- `Coordinator/core/context/` — request/context analysis and result state.
- `Coordinator/core/keywords/` — deterministic keyword/domain registries and matching.
- `Coordinator/core/services/` — service/provider abstractions.
- coordinator/model/router/planning components — choose capabilities and execution paths.

### Phase 2 — Coordinator intelligence and instrumentation
**Goal:** make routing, planning, model selection, and execution measurable rather than one hard-coded path.

Responsibilities include model registry/selection, coordinator state, capability routing, performance instrumentation, and deterministic fallbacks.

### Phase 3 — Semantic search and evidence intelligence
**Goal:** turn raw search into a validated, source-grounded evidence dataset that an answering model can safely consume.

Phase 3 is intentionally layered: query -> validated evidence -> downstream reasoning, not query -> unchecked LLM answer.

#### 3.1 Semantic understanding and search validation

| Phase | Purpose | Key files/classes |
|---|---|---|
| 3.1.12 | 5WH semantic search validation | `core/semantics/`, `core/search/fivewh_validator.py`, search context/evaluation |
| 3.1.13 | Multi-provider search aggregation | `core/search/aggregator.py`, provider manager selection, `SearchService` |
| 3.1.14 | Answerability evidence gate | `core/search/answerability.py`, `FactAwareAnswerabilityValidator`, `SearchEvaluator` |
| 3.1.15 | Deterministic sense resolution + fact extraction | `core/context/sense.py`, `SenseResolver`, `core/search/fact_extractor.py`, `SearchFact` |
| 3.1.16 | Semantic Builder/Judge/Manager retry loop | semantic loop builder/judge/manager, retry/termination policy, regression tests |
| 3.1.17 | Project-state continuity baseline | `AIOS_STATE/`, repository-resume workflow, persistent phase/branch/task records |
| 3.1.18 | Stabilization and integration verification | retry/contract repairs, answerability precedence, semantic-loop integration tests, full-suite verification |

#### Builder / Judge / Manager

```text
Original Query
     |
     v
  BUILDER  ---> evidence/search dataset
     |
     v
   JUDGE   ---> pass / fail + structured feedback
     |
     +---- PASS ----> validated dataset -> downstream LLM
     |
     +---- FAIL ----> MANAGER records attempt
                         |
                         v
                    BUILDER + feedback
                         |
                         +----> next attempt
```

**Builder** constructs or reconstructs the dataset, preserves the original query, and injects judge feedback into retries.

**Judge** evaluates semantic alignment and answerability, returning structured reasons for failure.

**Manager** owns retry counting, feedback propagation, attempt history, repeated-build detection, acceptance, and retry-budget termination.

#### 3.3 User Awareness Layer (`core/user/`)
**Goal:** provide a safe, neutral base `UserProfile` on initial install that progressively captures explicit user details and answer-shaping preferences into untracked `Coordinator/data/user_profile.json` so model responses match user intent and save tokens, while keeping deep long-term memory and Graphify interconnections for Phase 5.

Key files: `Coordinator/core/user/profile.py` (`UserProfile`), `Coordinator/core/user/manager.py` (`UserManager`), `Coordinator/core/prompt/blocks/profile_block.py` (`ProfileBlock`), `Coordinator/core/prompt/planner.py`.

#### 3.5 Adding Collaborators & Governance
**Goal:** enable GitHub collaborators to propose bug fixes, skills, and tools via PRs without deviating from `main_user`'s linear phase progression or accessing `main_user`'s personal `user_profile.json`.

Key files: `COLLABORATOR_HANDOFF.md`, `AIOS_STATE/RECOMMENDATIONS.md`, `future_proposals/`, `Coordinator/core/user/` (`owner` vs `collaborator` isolation), `Coordinator/core/system/recommendations.py`.

### Phase 4 — Answer synthesis and tool-aware execution
**Goal:** pass only validated evidence to the appropriate LLM/tool executor and preserve provenance into the final answer.

Key files: `Coordinator/core/synthesis/synthesizer.py` (`AnswerSynthesizer`, `SynthesisResult`), `Coordinator/core/tools/executor.py` (`ToolExecutor`), `Coordinator/core/tools/calculator.py` (`CalculatorTool`), `Coordinator/core/prompt/blocks/tool_block.py` (`ToolBlock`), `Coordinator/core/decision/engine.py`.

### Phase 5 — Memory and long-running task state
**Goal:** durable memory, background task continuity, caching, resumable workflows, and scheduler state.

#### 5.1 Memory foundation
Storage contracts, JSON persistence, schema validation, unique identity, atomic writes, and deterministic create/read/update/delete lifecycle. All regression tests use isolated storage.

#### 5.2 Memory intelligence
Retrieval relevance, recency and importance, integration across memory layers, deterministic ranking, and explicit provenance/source attribution. Begin only after 5.1 exit criteria are satisfied.

#### 5.3 Durable task state
Persistent job identity, status, results, failure records, and controlled recovery/resumption.

#### 5.4 Caching
Defined cache ownership, expiration, invalidation, and clean-state regression coverage.

#### 5.5 Integration and verification
Coordinator integration, end-to-end memory/task tests, recovery verification, and synchronized project documentation.

**Phase 5 constraints:** begin with local JSON storage; defer Qdrant until demonstrated need; Graphify requires separate approval; AnythingLLM is not in implementation scope; scheduler execution remains controlled and sequential.

**Stem 5.1.1 — complete and locally verified:** injected storage, delete-by-ID, isolated pytest temporary stores, synthetic fixture tokens, provenance assertions, and selectable memory regression tests. Focused: **6 passed in 0.25s**; full Coordinator suite: **84 passed, 3 subtests passed in 3.03s** (both exit 0).

**Stem 5.1.2 — complete and locally verified:** explicit JSON persistence validation, `MemoryStorageError`, required/optional field and enum validation, validation-before-write, and backward-compatible defaults. Focused: **12 passed in 0.24s**; full: **90 passed, 3 subtests passed in 2.34s** (both exit 0).

**Stem 5.1.3 — complete and locally verified:** unique IDs on load/save/append and atomic persistence using a same-directory temporary file, flush, `fsync`, and `os.replace`. Replacement failure preserves the prior file and cleans the temporary file. Focused: **16 passed in 0.94s**; full: **94 passed, 3 subtests passed in 11.57s** (both exit 0; local Windows results supplied by the user).

**Stem 5.1.4 — memory lifecycle consistency (complete and locally verified):** storage and manager update-by-ID, validating candidates before storage access, preserving stable identity and unrelated records; missing targets return `False` without creating records or rewriting storage. Focused long-term suite: **21 passed in 1.32s**; full Coordinator suite: **99 passed, 3 subtests passed in 5.99s**; both exit 0 on synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`.

**5.1 exit gate:** all create/read/update/delete contracts are deterministic; identity and provenance are retained; missing-target and failed-write behavior is safe; isolated long-term tests and the full Coordinator suite pass.

### Phase 6 — Autonomous operating system layer
**Goal:** multi-agent/tool coordination, permissions, event triggers, task queues, recovery, and observability.

### Stable AIOS
A dependable continuously running personal AIOS with predictable termination, provenance preservation, fallbacks, resumable tasks, and green regression tests.

### Expanded AIOS
Optional integrations such as travel monitoring, academic workflows, photography/event systems, NAS/storage, local models, application generation, and external automation. These must plug into the coordinator rather than become special cases in core semantic/search logic.

## Inventory rule

When a file/class is added, removed, renamed, refactored, or made obsolete, update the phase inventory and current state. The roadmap describes responsibility; the code and tests remain authoritative for exact behavior.

## Current synchronization state

Phase 3.2.1v2, Phase 3.2.2, Phase 3.3 (`core/user/`, PR #16), Phase 3.5
(collaborator governance, PR #17), and **Phase 4** (answer synthesis &
tool-aware execution) are complete and verified at **78 passed, 3 subtests
passed** in Coordinator `pytest`, **2 passed** in `local_agent` unit tests, and
**3/3 passed** in live `R1`/`R2`/`R3` regression (`129.89s`).

Phase 5.1 — Memory foundation is complete and integrated into `main` via PR #21 (squash merge commit `b2a3448a0a4e5af49f76e1d3b4335e1610224d39`): Stems 5.1.1–5.1.4 are implemented and locally verified; all 5.1 exit criteria are met. Latest Windows verification (Stem 5.1.4, synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`): focused long-term suite **21 passed**; full Coordinator suite **99 passed, 3 subtests passed**. Phase 5.2 memory-intelligence scope review is next. PR #21 is merged; Phase 5.2 memory-intelligence scope review is next.
