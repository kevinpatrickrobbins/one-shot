# Orchestration Engine

> Distilled from: net-new to one-shot. Re-sync when: the pipeline shape in `DESIGN.md` changes.

This is the engine the `one-shot` skill runs. It defines the run loop, the resume state, the contract
every stage subagent returns, the gate policy, and the per-stage dispatch table. Read this together
with `08-decisions-ledger.md` (how decisions are deferred or blocked).

The orchestrator runs in the **main context** and stays lean: it dispatches each stage to a **fresh
subagent**, reads a small structured result, updates state, and loops. The heavy work happens in the
subagents, so a large project never exhausts the orchestrator's context.

---

## 1. The run loop

```
1. Load .one-shot/run-state.json (or create it from the template on first run).
2. Find the first stage whose status is not `done`/`flagged` → the current stage. When stages 0–8
   are all `done`/`flagged`, the current stage is `finish`; run it (§8) and mark it `done`. The run
   ends when `finish` is `done`.
3. Run the current stage. **`init` (Stage 0, in SKILL.md) and `finish` (§8) are run inline by the
   orchestrator** — they are bookkeeping. **Stages 1–7 are each dispatched to a fresh subagent**,
   pointed at the stage's reference file (§6), given the target dir, the concept, and the named prior
   artifacts.
4. Read the subagent's structured result (§4). Write its artifacts + status into run-state.
5. If the stage has a gate (§5): run it. If it fails, dispatch an improve subagent and re-gate,
   up to budget.max_gate_retries. Then either pass, or mark `flagged` and log a RISK.
6. Persist run-state. Loop to step 2.
```

The orchestrator **never pauses to ask the human** "should I continue?" — it runs until all stages
are `done`/`flagged` (then Finish) or a stage is `blocked` (fatal; halt with a report). Deferrable
decisions are logged and the run continues (see `08-decisions-ledger.md`).

---

## 2. run-state.json

The resume ledger, at `<target-dir>/.one-shot/run-state.json`. Template:
`assets/templates/run-state.json`; validator: `assets/templates/validate_run_state.py`.

- **`schema_version`** — `1`.
- **`concept`**, **`target_dir`** — the run inputs.
- **`current_stage`** — the stage being worked (or last completed).
- **`budget.max_gate_retries`** — improve passes per gate before proceed-with-flag (default 3).
- **`budget.max_remediation_cycles`** — audit→fix→re-audit cycles before remaining findings become
  RISKs (default 3).
- **`stages`** — the 9 stages, each `{ status, gate?, artifacts? }`.
- **`flags`** — accumulated RISK entries `{ id, stage, issue, severity, logged_to }`. RISK ids are
  `R-NNN` (allocated by the orchestrator, see §4); `logged_to` is the literal `"DECISIONS.md#risks"`.

**Status enum:** `pending` · `in_progress` · `done` · `flagged` (proceeded with a logged risk) ·
`blocked` (fatal — run halted here).

**Resume rule:** re-running re-enters at the first stage that is not `done`/`flagged`. A stage left
`in_progress` (interrupted mid-run) is **restarted cleanly** — its partial artifacts are overwritten,
not appended. Because each stage writes durable artifacts (files in the repo) and the orchestrator
records them in run-state, a resumed run does not redo completed stages.

---

## 3. Stages

| # | key | name |
|---|-----|------|
| 0 | `init` | Initialize repo + run-state + DECISIONS.md |
| 1 | `prd` | Product definition (PRD) |
| 2 | `stack_infra` | Stack, infrastructure & vendor selection |
| 3 | `contracts` | Architecture contracts + operational substrate |
| 4 | `design` | Design system + UX flows + aesthetic direction (**conditional — UI projects only**) |
| 5 | `tickets` | Derive implementation tickets |
| 6 | `implement` | Implement tickets (wave loop) |
| 7 | `code_audit` | Codebase audit |
| 8 | `remediate` | Remediate audit findings |
| 9 | `finish` | Final report |

**Conditional stages.** `design` runs only when the project has a UI surface (web/mobile). For a
CLI / API / library, the orchestrator marks it `done` immediately with
`notes: "skipped — no UI surface"` (determined from the PRD surfaces + the stage-2 stack) and moves
on. A skipped stage is `done`, not a new status.

---

## 4. The stage-result contract

Every stage subagent ends by returning **exactly this JSON object** (and nothing else) so the
orchestrator can act on it without parsing prose:

```json
{
  "stage": "prd",
  "status": "done",
  "artifacts": ["docs/architecture/01-product/definition.md", "..."],
  "gate": { "ran": true, "score": 4.6, "threshold": 4.0, "passed": true, "findings": [] },
  "decisions": [
    { "id": "D-001", "type": "deferred", "summary": "product name", "placeholder": "TimeTrace" }
  ],
  "notes": "one or two sentences for the logbook"
}
```

- **`status`** — `done`, `done_with_concerns`, `needs_context`, or `blocked` (the subagent-driven
  status model). The orchestrator maps each to a run-state status:

  | subagent result | orchestrator action | run-state status |
  |-----------------|--------------------|------------------|
  | `done` | run the gate (§5) | `done` or `flagged` |
  | `done_with_concerns` | read concerns, then run the gate | `done` or `flagged` |
  | `needs_context` | provide the missing context, re-dispatch | stays `in_progress` |
  | `blocked` | assess: add context & retry / stronger model / split task / halt | `blocked` if unresolved |

- **ID allocation** — the orchestrator (not the stage) owns `D-`/`B-`/`R-` numbering. A stage
  *proposes* decisions in its result; the orchestrator assigns the next free global id when
  reconciling `DECISIONS.md`, so ids stay unique across stages.
- **`gate`** — present only if the stage self-ran a check; `findings` is a list the improve loop acts
  on. (For most stages the orchestrator dispatches the gate separately per §5; a stage may also
  pre-check itself.)
- **`decisions`** — every deferral/block the stage made, so the orchestrator can reconcile
  `DECISIONS.md`. `type` ∈ {`deferred`, `blocked`}.

---

## 5. Gate policy

Each producing stage has a gate with an explicit **threshold** (§6). After the producer returns:

1. Dispatch the gate subagent(s) — run independent gates in parallel (separate dispatches).
2. If the result meets threshold → mark the stage `done`.
3. If not → dispatch an **improve subagent** with the gate's specific findings; re-run the gate.
   Repeat up to `budget.max_gate_retries` (default 3).
4. Still below threshold after the budget → mark the stage **`flagged`**, append a RISK (id `R-NNN`)
   to `flags` and to `DECISIONS.md` (Risks table). The pipeline **continues**.
5. A **fatal** condition — a prerequisite artifact is missing, or the code genuinely cannot be made
   to build — marks the stage **`blocked`** and halts the run with a report. This is the only
   non-Finish stop.
6. **Finding rooted in a pre-owned file.** If a gate finding's root cause lives in a file owned by an
   earlier stage (`01-product/*` owned by stage 1; `STACK.md` / `adr/*` owned by stage 2; any prior
   stage's output), the improve loop must **not** edit that file — only a file's owning stage edits
   it. Re-dispatch the **owning stage** with the specific finding for a scoped fix at source, then
   re-run the affected gate. If the owner can't resolve it within the retry budget, log a RISK. So
   pre-owned files stay byte-identical unless their own stage was re-dispatched — never touched by a
   downstream stage or another stage's improve loop.

---

## 6. Dispatch table

For each stage: the reference the subagent follows, the prior artifacts it receives, and its gate +
threshold.

| Stage | Reference | Inputs | Gate · threshold |
|-------|-----------|--------|------------------|
| `init` | SKILL.md Stage 0 (inline) | concept, target dir | — |
| `prd` | `01-prd.md` | concept | PRD judge · mean ≥ 4.0, no dim < 3 |
| `stack_infra` | `02-stack-infra.md` | PRD | stack-fit/cost/license/vendor audit · reqs met, vendors chosen on merit, no disallowed license, no MVP-scale cost cliff |
| `contracts` | `03-contracts.md` (+ `04-contracts-audit.md` for the gate) | PRD, STACK.md, ADRs | contracts-audit + security-design · zero high-severity findings |
| `design` *(conditional — UI only)* | `04b-design.md` | PRD, contracts | design/UX review · distinctive, usable, accessible, consistent |
| `tickets` | `05-tickets.md` | contracts, design | tickets-audit (`scope=pre-code`) · no format/dep/fidelity errors |
| `implement` | `06-coding-run.md` | tickets, contracts | per wave: build + tests/CI green; see §7 wave loop |
| `code_audit` | `07-codebase-audit.md` | code | produces findings → remediation tickets (no pass/fail; gates at remediate) |
| `remediate` | `06-coding-run.md` + `07-codebase-audit.md` | remediation tickets | re-audit · zero critical/high (or cycle budget hit → RISKs) |
| `finish` | this file §8 | run-state, DECISIONS.md | — |

`01-product/*`, `STACK.md`, and `adr/*` are **pre-owned** by stages 1–2; the `contracts` stage
references them and never re-drafts or gap-flags them (see `03-contracts.md`).

---

## 7. The implement wave loop (stage 5) and remediation (stage 7)

`implement` is itself a loop (see `06-coding-run.md` for the full procedure):

```
for each wave (dependency-ordered):
    plan wave → per-ticket implement + commit → build + tests/CI gate
      → wave review (code-review + security-review essentials + scoped contracts-audit)
      → remediate review findings
      → tickets-audit (scope=delta: this wave's tickets + created + blast radius)
until no open implementation tickets remain
→ tickets-audit (scope=full)        # one full-backlog sweep before code_audit
```

`remediate` (stage 7) reuses the same coding engine on the remediation tickets that `code_audit`
filed, then re-runs `codebase-audit`. Loop up to `budget.max_remediation_cycles` (default 3); any
finding still open after that becomes a RISK rather than looping forever. After remediation, run one
`tickets-audit (scope=full)`.

---

## 8. Finish (stage 9) — final report

`finish` is selected like any stage (it is the first non-`done` stage once 0–8 are `done`/`flagged`),
but the orchestrator runs it **inline** rather than dispatching it. It writes the final report to
`docs/one-shot-report.md` and a closing LOGBOOK entry, then marks `finish` `done` — which ends the
run. The report explicitly lists any **conditional stage that was skipped** (e.g. "Design — skipped,
no UI surface") so the skip rationale survives outside run-state.

```
# one-shot run report — <concept>

Result: <built & green | green with N flagged risks | blocked at <stage>>

Stages: <per-stage status line>
Built:  <what was produced — key dirs/files; build + test status>

Deferred decisions: <count>   (see DECISIONS.md — placeholders chosen, need ratification)
Blocked actions:    <count>   (see DECISIONS.md — queued for you: deploy, accounts, secrets, …)
Flagged risks:      <count>   (gates that didn't meet bar after the retry budget)

Recommended next steps: <the highest-value items from the blocked/deferred/risk queues>
```

The report's job is to be honest: it states plainly what met bar, what was deferred, and what a human
must now do — so nothing the run couldn't safely decide is silently lost.

---

## 9. Written artifacts are guaranteed

Every stage's named outputs are **required pipeline artifacts** that must land on disk: the contracts,
`STACK.md` + ADRs, the design system, **`docs/audits/findings.md`**, remediation tickets in
`docs/TICKETS.md`, and `docs/one-shot-report.md`. If a dispatched stage subagent is constrained from
writing certain files (e.g. a runtime convention that discourages writing report `.md` files), the
**orchestrator writes them from the stage's returned structured result** — the artifact lands
regardless. A stage's findings/report are pipeline data, not an agent's human-facing summary, so this
guarantee is not optional.
