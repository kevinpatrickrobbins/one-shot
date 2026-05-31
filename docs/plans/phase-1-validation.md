# Phase 1 validation — orchestration core

A fresh subagent acted as the orchestrator on a fully-stubbed run (concept: "a tiny URL shortener"),
exercising the engine end-to-end.

## Result: PASS (control flow), 7 doc gaps found and fixed

The core state machine worked as written: init → all 9 stages advance pending→done, an
interruption-and-resume mid-run re-entered at the correct stage, a forced gate-miss ×3 produced a
`flagged` stage + RISK in both run-state and DECISIONS.md and the run continued, deferred/blocked
decisions reconciled into DECISIONS.md, and the finish report rendered. The run-state validator
stayed green at every transition.

## Gaps found (all fixed in this phase)

1. **Finish never marked itself done** — loop termination was circular. Fixed: §1/§8 now state `finish`
   is selected like any stage, run inline, marks itself `done`, ending the run.
2. **RISK ids had no convention** — fixed: `R-NNN`, allocated by the orchestrator (§2/§5, 08).
3. **`logged_to` shape vague** — fixed: literal `"DECISIONS.md#risks"` (§2).
4. **Subagent status set didn't map to run-state enum** — fixed: explicit mapping table in §4.
5. **Validator weaker than documented schema** — fixed: now checks `current_stage` present and ∈
   stages, `concept`/`target_dir` are strings, and each `flags` entry has its required keys.
   Verified the new checks fire on malformed input and the template still passes.
6. **init/finish inline-vs-dispatched unstated + §6 init row pointed at wrong section** — fixed:
   §1 states init & finish are orchestrator-inline, stages 1–7 dispatched; §6 init row corrected.
7. **Decision-id allocation across stages unspecified** — fixed: orchestrator owns `D-`/`B-`/`R-`
   numbering at reconcile time (§4, 08).
