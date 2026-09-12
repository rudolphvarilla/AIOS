# Current Phase

## Active phase
**Phase 3.2.2 — Real execution-path audit and integration**

## Current goal
Use the completed local-agent regression capability to close demonstrated gaps
between semantic/search components and real Coordinator execution, one focused
Stem at a time.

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

## Current task after the regression gate
The local-agent Stem has demonstrated its intended behavior and is pushed for
review. Do not change the local-agent contract unless a concrete runner defect
is found. The routing issue is corrected; the real R2 run revealed the next
separate integration issue: 5WH validation requires evidence for the generated
user-purpose field (`why: to identify`), so it rejects otherwise sufficient
Mount Apo evidence. Investigate that validator contract on a separate Stem.

The full regression also establishes that the R1 search/evidence path reached
answerability acceptance before failing during downstream model execution;
investigate that latency separately from 5WH validation.

## Boundaries
- Do not modify `coordinator.py` for local-agent reporting.
- Do not expose a raw shell or remote transport.
- This work is a Phase 3.2.1v2 Stem; it does not alter the Phase 3.1 semantic
  search architecture.
