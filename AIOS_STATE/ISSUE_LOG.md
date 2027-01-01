# Resolved Issue History

This file permanently records resolved AIOS issues and the engineering history
behind their resolution. Do not reduce entries to a one-line fix summary or
rewrite old entries when later implementation changes; link follow-up issues.

---

## AIOS-5WH-001 — Inferred WHY purpose incorrectly treated as required evidence

- **Status:** RESOLVED
- **Affected area:** Phase 3 semantic understanding / 5WH validation; R2 factual-search regression
- **First recorded:** 2026-11-30
- **Resolution verified:** Phase 3.2.2 purpose-validation Stem, with subsequent end-to-end confirmation on 2026-12-09, 2026-12-17, and 2026-12-28
- **Relevant work:** `phase-3.2.2-5wh-purpose-validation`; stacked Phase 3.2.2 work merged through PRs #12/#13 and the integration chain into `main`. The later model-generation latency fix was separate from this 5WH defect.

### Expected behavior

For a factual query such as `tallest mountain in the philippines`, the system
should recognize the request as a factual information query, route it to
search, retrieve relevant evidence, and validate that evidence against the
user's actual request. A model-inferred explanation of why the user might want
the information must not become a mandatory requirement unless the user
explicitly supplied that purpose.

### Observed behavior

The R2 routing correction successfully selected search and retrieved Mount
Apo evidence, with the real run completing in approximately 60.9 seconds.
However, 5WH validation rejected the result because the generated WHY field
contained `to identify` and was treated as required evidence. This blocked
otherwise relevant factual evidence from passing the validation gate.

### Investigation and evidence

- The issue was identified during the 2026-11-30 Phase 3.2.2 real-execution
  audit.
- The R2 routing Stem had already corrected the search-routing path: the real
  query selected search and retrieved Mount Apo evidence.
- The validator treated every non-empty 5WH field as required evidence. That
  made an inferred/generated WHY value behave like an explicit user-provided
  purpose.
- The runner's earlier success status established process execution, not
  answer correctness; the R2 output audit exposed the validation defect.
- The canonical R2 validation run after the purpose-validation change
  normalized the invented purpose to `none provided` and accepted the
  evidence at 0.93 without retry. At that intermediate point, the request
  proceeded to a separate downstream model-generation timeout.

### Confirmed root cause

The 5WH evidence validator did not distinguish explicit user intent from an
inferred or model-generated purpose. It treated a non-empty generated WHY
field as a mandatory evidence-alignment requirement even when the user had
not stated a purpose.

### Resolution

The Phase 3.2.2 5WH-purpose validation Stem normalized an invented/inferred
purpose to `none provided`. Explicitly provided purpose information remained
eligible for validation. This prevented an unsupported inferred WHY value
from rejecting relevant evidence while preserving validation when the user
actually supplied a purpose.

The downstream model-generation timeout was not part of this issue's root
cause. It was addressed separately by the Phase 3.2.2 model-registry and
generation-latency work; it is recorded here only to preserve the chronology
and distinguish the two failure modes.

### Verification

- R2 routing Stem: focused tests passed; the 55-test Coordinator suite passed;
  a real 90-second-bounded R2 run selected search, retrieved Mount Apo
  evidence, and completed in 60.9 seconds.
- 5WH-purpose validation Stem: 7 focused tests passed and the 56-test
  Coordinator suite passed. The canonical R2 run converted the invented
  purpose to `none provided` and accepted evidence at 0.93 without retry.
- After the separate downstream generation fix, the 2026-12-09 live R1/R2/R3
  regression passed 3/3; R2 answered Mount Apo.
- The 2026-12-17 live R1/R2/R3 regression passed 3/3; R2 reported a 5WH score
  of 0.93 and answered Mount Apo.
- The 2026-12-28 live R1/R2/R3 regression passed 3/3 in 129.89 seconds.
  R2 was grounded, retained 8 facts and 5 sources, and answered Mount Apo at
  2,956 metres. The full Coordinator suite at that milestone passed 78 tests
  plus 3 subtests.

### Rejected or insufficient approaches

- Treating every populated 5WH field as mandatory evidence was the behavior
  that caused the defect and was not retained.
- Fixing search routing alone was insufficient: R2 could retrieve evidence
  and still be rejected by the 5WH validator.
- Raising downstream model timeouts would not have corrected the 5WH
  validation contract. The later generation-latency work addressed a distinct
  subsequent failure.

### Remaining limitations

This record establishes resolution of the reported inferred-WHY/R2 regression.
It does not claim that every possible 5WH interpretation or semantic edge
case has been exhaustively tested. 5WH remains an active component of the
semantic pipeline and should continue to be covered by focused tests and real
regressions when its behavior changes.

