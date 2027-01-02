# AIOS Handoff for Coding Assistants

This document is the durable starting point for an AI coding assistant taking
over AIOS work. Read it with `AIOS_STATE/INDEX.md`, then verify the working tree
before changing code. It is intentionally a summary and navigation map; the
code and tests are the authority for exact behavior.

## What AIOS is

AIOS is an **Artificial Intelligence Operating System**: a modular local
assistant that understands a request, selects capabilities and models, gathers
and validates evidence when needed, builds a controlled prompt, executes it,
and retains useful state. It is not meant to be a single raw LLM call.

The intended system flow is:

```text
User request
  -> semantic understanding / 5WH
  -> planning, decision, routing, model and tool selection
  -> optional live search
  -> validated evidence (Builder -> Judge -> Manager)
  -> prompt construction and model execution
  -> output, memory, background work, performance diagnostics
```

`Coordinator/coordinator.py` remains the interactive composition root and
Coordinator. Supporting runners must not move development-output ownership into
it.

## Resume protocol

1. Inspect `git status --short --branch` and do not erase unrelated changes.
2. Read, in order:
   - `AIOS_STATE/INDEX.md`
   - `AIOS_STATE/CURRENT_PHASE.md`
   - `AIOS_STATE/CURRENT_BRANCH.md`
   - `AIOS_STATE/PROJECT_ROADMAP.md`
   - `AIOS_STATE/RECOMMENDATIONS.md` (alert `main_user` if any pending collaborator recommendations or `future_proposals/` items exist for the starting phase)
   - this file (and `COLLABORATOR_HANDOFF.md` when acting for a collaborator).
3. Read the source and tests named by the active task before proposing a fix.
4. Use a focused **Stem** for a concrete hypothesis. Test it against both unit
   coverage and the real execution path. Prune it if it does not solve the
   demonstrated problem.
5. After a successful test gate, update the current goal and branch/stem files
   before beginning the next task. Commit deliberately; push and merge are
   separate actions. Never merge a stem directly into `main` without review.

The state-file authority order is: code/tests, roadmap, current phase, current
branch, then chat history.

## Assistant instruction files

`CLAUDE.md` and `Gemini.md` are maintained at the repository root alongside this handoff. Preserve both files. The owner has directed that `Gemini.md` remain unchanged so Gemini can update its own instructions; do not edit or reconcile it. Keep this handoff as the cross-assistant project-status source, while respecting each assistant's instruction file.

## Current status and immediate task

Current integration branch: `main`. Phase 5.1 was merged from `phase-5-memory-task-state` by PR #21 (squash merge, 2027-01-01). Stem 5.2.1 is implemented on `phase-5.2-memory-intelligence` and awaits PR review.

The local-agent regression runner was implemented, tested, committed, and
merged into `main`. It runs the three real Coordinator queries and outputs one
structured JSON report. The runner itself is working; do not redesign it.

Latest live regression, 2026-12-28, with a 300-second limit per case (all 3/3
passed in 129.89s total, empty `stderr`):

| Case | Query | Result | Evidence |
|---|---|---|---|
| R1 | `current weather in philippines` | pass, 68.88s | `Use Search: True` (deterministic sorted-domain check); `Grounded: True`, `10` facts, `5` `Sources:` preserved (`qwen2.5:1.5b`). |
| R2 | `tallest mountain in the philippines` | pass, 42.72s | `Use Search: True`; `Grounded: True`, `8` facts, `5` `Sources:` preserved; answered Mount Apo (`2,956 m`). |
| R3 | `what is 2+2` | pass, 18.29s | `Use Search: False`; `Grounded: False`; answered `4` cleanly (`profile: OFF`, `tool: OFF`). |

Completed through **Phase 4 — Answer synthesis and tool-aware execution**:

1. `core/decision/engine.py`: deterministic sorted-domain evaluation prioritizing
   `search=True` over `search=False`.
2. `core/tools/` (`ToolConfig.runner`, `CalculatorTool`, `ToolExecutor`) &
   `core/prompt/blocks/tool_block.py`: tool-aware execution boundary (keeping
   `AnythingLLM`, `Qdrant`, and `Graphify` `available=False` for Phase 5).
3. `core/synthesis/synthesizer.py`: deterministic `AnswerSynthesizer` preserving
   `Sources:` provenance, tool attribution, and missing-measurement caveats.

Completed Phase 5 Stems: **5.1.1 — Isolated storage/lifecycle baseline**, **5.1.2 — Persistence validation**, **5.1.3 — Unique identity and atomic persistence**, **5.1.4 — Memory lifecycle consistency**, and **5.2.1 — Deterministic retrieval relevance and attribution**. The 5.1 memory-foundation exit criteria are met. PR #21 was merged into `main` (merge commit `b2a3448a0a4e5af49f76e1d3b4335e1610224d39`). Stem 5.2.1 is verified locally on the new Phase 5.2 stem.

Latest local Windows verification supplied for Stem 5.1.4 on synchronized commit `bcd2b7c868bcf88817711c7bf7f8fe233eed8d75`:
- Focused long-term suite: **21 passed in 1.32s**, exit code 0.
- Full Coordinator suite: **99 passed, 3 subtests passed in 5.99s**, exit code 0.
- Both runs used separate project-local pytest basetemp directories with cache disabled.

Previously verified gates:
- Stem 5.1.2: focused **12 passed in 0.24s**; full **90 passed, 3 subtests passed in 2.34s**; both exit 0.
- Stem 5.1.1: focused **6 passed in 0.25s**; full **84 passed, 3 subtests passed in 3.03s**; both exit 0.

Implemented on `phase-5-memory-task-state`:
- Injected storage backends into the long-term manager and retrieval service.
- Added delete-by-ID and identity-preserving update-by-ID through storage and manager.
- Added assertion-based synthetic-fixture tests using isolated pytest `tmp_path` stores and explicit test provenance.
- Added selectable `memory_sandbox` and `memory_regression` pytest markers.
- Validated JSON document/record shapes, enums, optional fields, and legacy defaults with `MemoryStorageError`.
- Enforced unique IDs and atomic persistence using a same-directory temporary file, flush, `fsync`, and `os.replace`.
- Added lifecycle tests for update success, missing targets, preserved IDs, unrelated records, and provenance.

**Current Phase 5.2.1 record:** retrieval now normalizes query/title/summary/keywords, matches whole words and consecutive multi-word keywords, handles CJK substrings, validates limits, preserves existing weights and importance bonuses, sorts deterministically with recency/ID fallback, and renders bounded long-term memories with ID/title/summary/source through `LongTermBlock`. Focused tests: **40 passed in 1.48s**. Full Coordinator suite: **118 passed, 3 subtests passed in 6.96s**. UTF-8 R1–R3 live regression: **3/3 passed**. The default cp1252 environment still fails R1 at the known Unicode console boundary; no Phase 5.2 traceback was observed.

**Next:** review and separately authorize the remaining 5.2 intelligence scope. Access-count mutation, confidence/reason generation, broader CJK tokenization, Qdrant, and Graphify remain deferred. Keep all tests on isolated temporary paths; never target the default application memory file. Do not introduce a broad production memory clear/reset API. AnythingLLM remains outside Phase 5 implementation scope.

Keep the earlier Windows `cp1252` console-encoding error separate; it did not reproduce during the 2026-12-09, 2026-12-17, or 2026-12-28 live regressions.

## 5WH completion status

The 5WH semantic-understanding and validation work is implemented and integrated.
The later R2 purpose-validation defect is also resolved; it is not an open
Phase 5 task.

The important regression was the factual query `tallest mountain in the
philippines`. Search routing retrieved Mount Apo evidence, but the 5WH
validator rejected the evidence because a model-generated `why: to identify`
was treated as a required user-provided purpose. The validator was checking
every non-empty 5WH field as though it were explicit user intent.

The Phase 3.2.2 5WH-purpose validation Stem normalized an inferred/invented
purpose to `none provided`, while retaining validation when a purpose was
actually explicit. The canonical R2 run then accepted the search evidence
(Judge/5WH evidence score 0.93) without retry. A downstream model-generation
timeout remained at that intermediate point and was addressed separately by
the model-registry/latency work.

End-to-end evidence after the downstream fix:
- 2026-12-09: R1/R2/R3 passed 3/3; R2 answered Mount Apo.
- 2026-12-17: R1/R2/R3 passed 3/3; R2 5WH score 0.93.
- 2026-12-28: R1/R2/R3 passed 3/3; R2 grounded, 8 facts, 5 sources, Mount Apo
  at 2,956 m.

See `AIOS_STATE/ISSUE_LOG.md` entry `AIOS-5WH-001` for the permanent issue
history. 5WH remains part of the semantic pipeline; do not treat this resolved
regression as evidence that every possible semantic edge case is exhausted.

## AI assistant and SpannerCG setup status

SpannerCG is a development-time code-exploration aid, not an AIOS runtime
dependency. Its setup status differs by assistant:

| Assistant | SpannerCG status | Operational note |
|---|---|---|
| ChatGPT | **Complete** | Repository connection and SpannerCG exploration are working. |
| Gemini Antigravity | **Paused until 2027-01-04** | Setup is not complete. Revisit this status and update the handoff after the connection is working. |
| Claude | **Unusable for the current workflow** | GitHub connection could not be established in the attempted setup. Local-machine changes may be possible, but without reliable GitHub access they can diverge from the authoritative repository. Do not treat Claude's local state as authoritative; reconcile any proposed changes against GitHub `origin` before use. |

These assistant-tooling limitations do not block AIOS development. GitHub
`origin` remains the single source of truth for tracked project state. Local
SpannerCG indexes/configuration are machine-local and are not AIOS runtime
components. Reassess Gemini Antigravity on or after 2027-01-04 and update this
table when its setup is verified.

## Repository tree and navigation

```text
C:\AIOS\
├── AIOS_HANDOFF.md              # this durable assistant handoff
├── CLAUDE.md                    # Claude/Codex project operating instructions
├── Gemini.md                    # Gemini instructions; maintained by Gemini per owner direction
├── COLLABORATOR_HANDOFF.md      # onboarding & linear rules for GitHub collaborators
├── AIOS_STATE\                  # current goal, branch, roadmap, workflow, recommendations
├── future_proposals\            # staged future-phase collaborator code (cleaned per phase start)
├── Coordinator\                 # runnable AIOS application
│   ├── coordinator.py            # interactive composition root / main loop
│   ├── core\                    # domain modules; see map below
│   ├── data\                    # local application data
│   ├── docs\                    # Coordinator documentation
│   ├── models\                  # model configuration/assets
│   └── tests\                   # 90-test Coordinator regression suite
├── local_agent\                 # controlled local development runner
│   ├── agent.py                 # allowlisted actions and JSON reports
│   ├── run_agent.bat            # Windows entry point
│   └── tests\test_agent.py      # local-agent unit tests
└── Qdrant\                      # local vector-store-related data/service
```

Generated directories such as `.venv`, `__pycache__`, and `.pytest_cache` are
not source architecture. Do not treat `*_backup.py` files as active code unless
the current import path shows otherwise.

## Code map: where functions and classes live

Start with `Coordinator/coordinator.py:main()`. It drives the pipeline and is
the best way to trace actual behavior. The active modules are organized by
responsibility:

| Area | Primary files/classes | Responsibility |
|---|---|---|
| Pipeline state/control | `core/execution/pipelinestate.py:PipelineState`, `pipeline_controller.py:PipelineController`, `semantic_phase.py:run`, `intent_phase.py:run`, `context_phase.py:run` | ordered request lifecycle and shared state |
| Semantic interpretation | `core/semantics/analysis.py:SemanticAnalysisEngine`, `fivewh.py:FiveWHUnderstanding`, `result.py:SemanticResult` | semantic domains and 5WH extraction |
| Intent, planning, routing | `core/intent/llm_understanding.py:SemanticUnderstanding`, `core/decision/engine.py:DecisionEngine`, `core/planner/planner.py:build_plan`, `core/routing/router.py:CapabilityRouter`, `core/router.py:route` | interpret and select capabilities/search/model path |
| Search service | `core/services/search_service.py:SearchService`, `core/providers/manager.py:ProviderManager`, `duckduckgo.py:DuckDuckGoProvider` | obtain live search results |
| Search processing | `core/search/pipeline.py:SearchPipeline`, `filter.py:SearchFilter`, `ranker.py:SearchRanker`, `deduplicator.py:SearchDeduplicator`, `extractor.py:SearchExtractor`, `fact_extractor.py:SearchFactExtractor` | turn raw results into structured evidence |
| Search validation loop | `core/search/semantic_loop.py:SemanticSearchBuilder`, `SemanticSearchJudge`, `SemanticSearchManager`; `evaluator.py:SearchEvaluator`; `answerability.py:AnswerabilityValidator`; `fact_aware_answerability.py:FactAwareAnswerabilityValidator` | Builder -> Judge -> Manager evidence gate and retry policy |
| Prompt/execution | `core/prompt/builder.py:PromptBuilder`, `core/prompt/planner.py:PromptPlanner`, `core/prompt/blocks/profile_block.py:ProfileBlock`, `core/prompt/blocks/tool_block.py:ToolBlock`, `core/executor.py:execute`, `core/tools/executor.py:ToolExecutor`, `core/tools/manager.py:ToolManager` | assemble validated context, invoke tools, and execute |
| Answer synthesis | `core/synthesis/synthesizer.py:AnswerSynthesizer`, `SynthesisResult` | preserve source provenance, tool attribution, and epistemic caveats |
| User awareness | `core/user/profile.py:UserProfile`, `core/user/manager.py:UserManager` | safe base profile and untracked response-shaping preferences |
| Memory | `core/memory/manager.py:MemoryManager`, `working_memory.py:WorkingMemory`, `session_memory.py:SessionMemory`, `core/longterm/manager.py:LongTermMemoryManager` | working, session, and long-term memory |
| Output/debugging | `core/output/presenter.py:Presenter`, `developer_output.py:DeveloperOutput`, `core/developer/manager.py:DeveloperMode`, `core/performance.py:PerformanceMonitor` | user output, developer diagnostics, timing |
| Background work | `core/scheduler/manager.py:Scheduler`, `queue.py:BackgroundQueue`, `worker.py:BackgroundWorker` | queued/resumable background jobs |
| Tests | `Coordinator/tests/` grouped by `search`, `semantics`, `services`, `longterm`, etc. | executable behavior contracts |

Use ripgrep to locate a symbol before editing, for example:

```powershell
rg -n "class CapabilityRouter|def route" C:\AIOS\Coordinator
rg -n "Use Search|Travel handled locally" C:\AIOS\Coordinator
rg -n "class SemanticSearch|Answerability" C:\AIOS\Coordinator\core\search
```

## Local-agent contract

Invoke it from the repository root or any Windows directory:

```bat
C:\AIOS\local_agent\run_agent.bat verify
C:\AIOS\local_agent\run_agent.bat git-status
C:\AIOS\local_agent\run_agent.bat query "what is 2+2"
C:\AIOS\local_agent\run_agent.bat regression
```

`regression` runs R1/R2/R3 in order. It retains per-case command, working
directory, return code, stdout, stderr, elapsed seconds, and status
(`passed`, `failed`, or `timeout`) in a JSON report. `--timeout N` controls the
per-query bound. A report with `ok: false` is expected when an AIOS case fails;
it does not by itself mean the runner is defective.

## Coding style and design preferences

The owner prefers code that explains its purpose before its mechanics:

- Put a descriptive documentation block immediately before a non-trivial class,
  function, or logical implementation block. State intent, inputs/outputs,
  invariants, and why the block exists—not a restatement of syntax.
- Use descriptive names. Favor explicit data flow and small modules over clever,
  compressed abstractions.
- Preserve modular boundaries: routing routes; search validates evidence;
  prompts compose context; Coordinator orchestrates. Avoid one-off special cases
  in `coordinator.py`.
- Keep deterministic validators authoritative. Do not weaken retry semantics or
  public result contracts without regression tests.
- Add or update focused tests whenever behavior changes. Test the real pipeline
  when a problem is integration-specific.
- Keep debug/development output separate from orchestration responsibility.
- Use UTF-8 for documentation so punctuation renders correctly.

## Documentation rules

`AIOS_STATE/` is operational memory, not a duplicate code manual:

- `CURRENT_PHASE.md`: the active goal, acceptance criteria, results, and next
  authorized task.
- `CURRENT_BRANCH.md`: the actual checked-out stem/branch, scope, test gates,
  and branch-specific findings.
- `PROJECT_ROADMAP.md`: long-lived architectural direction and phase inventory.
- `WORKFLOW.md`: branch/test/push/merge discipline.
- `AIOS_HANDOFF.md`: cross-assistant resume guide; update it when architecture,
  project location, coding conventions, v1.0 definition, or immediate task
  changes materially.

After every successful test gate, update current-phase and current-branch state
before starting the next task. Keep entries factual: command/test, outcome,
commit/branch, and remaining evidence-backed issue. Do not claim a capability
is complete merely because a unit test passed if the real pipeline still fails.

## v1.0 requirements

AIOS v1.0 should be considered ready only when it provides a dependable local
AIOS foundation, not merely a collection of components. The minimum bar is:

1. A stable Coordinator lifecycle with predictable startup, completion,
   timeout, and shutdown behavior.
2. Correct intent/capability/search routing for representative factual, live,
   general, and tool-oriented requests.
3. Evidence-based live search: source collection, filtering/ranking,
   deterministic validation, answerability gating, and provenance preserved into
   the answer.
4. Bounded and observable model execution, including useful failure reporting
   rather than indefinite hangs.
5. Modular prompt, model, tool, memory, and service boundaries that can be
   replaced without rewriting Coordinator.
6. A green automated test suite plus real end-to-end regression cases covering
   the critical paths.
7. A controlled local development/recovery runner, project-state documentation,
   and reproducible diagnostics.
8. No public unauthenticated shell or remote-control exposure.

The current evidence means v1.0 is **not yet met**: routing correctness and
bounded model execution need further work.

## Envisioned future expansions

These are directions, not permission to implement them ahead of stabilization:

- **Phase 4:** answer synthesis with citations/provenance, tool-aware execution,
  and autonomous multi-step reasoning with specialized agents.
- **Phase 5:** durable memory, background continuity, caching, resumable tasks,
  watchers, schedules, and recovery.
- **Phase 6:** coordinated multi-agent operating-system layer, permissions,
  events, observability, and recovery.
- **Optional integrations after stability:** travel monitoring, academic
  workflows, photography/events, NAS and storage indexing, local model
  management, app generation, and external automation.
- **Infrastructure later:** mobile workstation/remote development, independent
  CI, crash-reproduction bundles, watchdog/recovery, and authenticated remote
  control. These must plug into the controlled local-agent boundary, never
  expose a raw shell.

## Verification commands

```bat
cd C:\AIOS\Coordinator
.venv\Scripts\python.exe -m pytest -q

cd C:\AIOS
Coordinator\.venv\Scripts\python.exe -B -m unittest discover -s local_agent\tests -v
local_agent\run_agent.bat regression
```

The complete real regression may take up to 900 seconds with the default
five-minute-per-case bound. Treat its JSON output as a diagnostic artifact and
summarize it in state documentation before taking the next action.
