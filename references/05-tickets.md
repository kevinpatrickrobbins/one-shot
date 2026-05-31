# Tickets — Derive & Audit

> Distilled from: tickets-and-logbook + tickets-audit. Re-sync when: either changes.

Stage 4 of the pipeline derives implementation tickets from the audited architecture contracts, and
this file is also the **single home of the tickets-audit sub-procedure** that the pipeline invokes at
three different cadences (see `00-orchestration.md` §6–§7). It has two clearly-labeled parts:

- **Part A — ticket derivation** (what the stage-4 subagent *produces*).
- **Part B — the tickets-audit sub-procedure** (the gate run at stage 4, and the per-wave + full
  sweeps run during stages 5 and 7), parameterized by a `scope`.

Everything needed is distilled into this file. Do **not** call the source skills at runtime.

The ticket store for a `one-shot` run is always **`docs/TICKETS.md`** (the flat-file format, seeded
from `assets/templates/TICKETS.md`). There is no Airtable / Linear / GitHub-Issues detection step:
the run owns its own repo and its own backlog, so the source is fixed. This keeps the whole procedure
deterministic and self-contained.

---

## Autonomous / no-stop contract

This stage never pauses to ask the human. It defers every human-only decision through the ledger
(see `08-decisions-ledger.md`):

- A genuinely low-stakes choice that an MVP can ship with a placeholder → mark it inline in the
  ticket body with `[[DECISION D-NNN: <short> ]]` and *propose* it in the result's `decisions` array.
- A credential / money / irreversible action a ticket would otherwise imply → mark `[[BLOCKED B-NNN]]`
  inline and propose it as a blocked decision.

The orchestrator owns all `D-`/`B-`/`R-` numbering — the subagent proposes decisions; it does **not**
assign final ids. Write the token with the id the orchestrator will reconcile, but treat the number
as provisional.

### Stage result the subagent returns

At the end of the stage (both the Part-A derivation run and any Part-B audit run), the subagent
returns **exactly this JSON object and nothing else**:

```json
{
  "stage": "tickets",
  "status": "done",
  "artifacts": ["docs/TICKETS.md", "docs/audits/tickets-audit-2026-05-30.md"],
  "gate": { "ran": true, "scope": "pre-code", "passed": true, "findings": [] },
  "decisions": [
    { "id": "D-007", "type": "deferred", "summary": "seed-data shape for T-014", "placeholder": "3 sample rows" }
  ],
  "notes": "Derived 18 tickets from 6 contracts; pre-code audit clean."
}
```

- `status` ∈ `done` · `done_with_concerns` · `needs_context` · `blocked`.
- `gate.scope` ∈ `pre-code` · `delta` · `full` (Part B); present whenever an audit ran.
- `gate.findings` is the list the improve loop acts on (each `{ severity, ticket, dimension, action }`).
- The audit report path (Part B) is included in `artifacts`; the backlog file `docs/TICKETS.md` is
  always an artifact.

---

# Part A — Ticket derivation

Turn the **contracts** (the audited `docs/architecture/**` tree, plus `STACK.md` and the ADRs) into a
backlog of implementation tickets in `docs/TICKETS.md`, conforming to one-shot's TICKETS.md template.

## Source of truth & the no-drive-by rule

Every ticket traces to a contract. The architecture tree is the spec; tickets are the executable
decomposition of it. The discipline carried over from `tickets-and-logbook`:

- **No untracked work.** Every meaningful change the implement stage will make must map to a ticket.
  If during derivation you spot work the contracts imply but don't cover, file a ticket for it and
  note the gap — don't silently expand scope.
- The ticket **body is the original spec**; once work starts, decisions/findings go in a logbook
  entry or a note, not by rewriting the body.

## Ticket body format (conforms to `assets/templates/TICKETS.md`)

One entry per ticket. Use the project's flat-file schema exactly — this is the canonical shape the
audit in Part B checks against:

```markdown
### T-NNN — <short imperative title>
- **Status:** open
- **Area:** <component / module — matches a contract's area>
- **Depends on:** <T-XXX, T-YYY  |  none>
- **Source contract:** <docs/architecture/...#section — the contract clause this implements>
- **Description:** <what to build>

  **Acceptance criteria:**
  - [ ] Testable criterion 1
  - [ ] Testable criterion 2

  **Testing:** how each criterion is verified (command, route, fixture).
```

Field rules:

- **ID** — `T-NNN`, zero-padded, sequential, dense (no gaps). The **orchestrator owns numbering**
  across the run; when deriving, allocate the next free `T-NNN` in order.
- **Title** — short imperative ("Add export route"), no ID prefix in the title text.
- **Area** — exactly one component/module, matching a contract area, so the audit can group tickets.
- **Source contract** — **mandatory and specific.** Cite the contract file *and the section/clause*
  (e.g. `docs/architecture/03-data/schema.md#exports-table`). A ticket with no real contract cite is
  a fidelity failure in Part B. This back-reference is what makes `scope=pre-code` fidelity checking
  possible.
- **Acceptance criteria** — checkbox list, each criterion *testable and specific* ("CSV downloads
  from `/export`", not "export works well"). Vague ACs are a content-quality finding in Part B.
- **Testing** — concrete verification per criterion. Not optional for non-trivial tickets.
- **Dependencies** — list the `T-NNN`s this ticket needs first, each implicitly "because …"; if a
  dependency is non-obvious, add the reason. `none` when free-standing.

Map the canonical `tickets-and-logbook` concepts onto these fields: *Problem*→Description (what's
needed), *Approach*→Description detail, *Dependencies*→Depends on, *Acceptance Criteria*→Acceptance
criteria, *Testing*→Testing. The flat-file schema *covers* every canonical concept; the audit checks
coverage, not field names.

## Status lifecycle

The one-shot flat-file lifecycle (a deliberate simplification of the canonical five-state model):

| Status | Meaning |
|---|---|
| `open` | Derived and ready to be picked up (scoped, dependencies listed). |
| `in-progress` | Actively being worked in a coding wave. |
| `blocked` | Cannot proceed — a dependency or a `[[BLOCKED B-NNN]]` external blocker, noted in the ticket. |
| `closed` | All acceptance criteria met, logbook entry written, code committed (SHA noted). |

Canonical `proposed`/`ready` both collapse to `open` here (a one-shot ticket is born fully scoped
from a contract, so there is no pre-scoping limbo). The audit in Part B remaps accordingly: an
`open` ticket with unresolved dependencies is the analogue of a canonical `blocked`/not-yet-`ready`
case and is flagged the same way.

A ticket is **not `closed`** until: (1) every acceptance checkbox is met (or a deferred one is noted),
(2) a `docs/LOGBOOK.md` entry exists, (3) code is committed and the commit SHA is recorded on the
ticket.

**Canonical closed representation.** "Closing" a ticket whose body carries metadata (`Source
contract`, acceptance criteria, etc.) does **not** mean physically relocating that multi-line body.
Instead, close it **in place**:

1. **Flip the ticket's `Status:` line in place** to `closed (<7-char SHA>)`, leaving the ticket body
   where it is in the file. The 7-char SHA is the closing commit.
2. **Add a one-row entry to the `## Closed` index table** in `docs/TICKETS.md` — `id | title | SHA` —
   so the closed set is scannable at a glance without reading every body.

The tickets-audit format/status checks (Part B, C1) read a ticket's status from its **in-place
`Status:` line**, not from which section the body sits in. Closing in place therefore keeps closure
deterministic (status is always where the parser looks) without bloating churn by moving multi-line
bodies around the file on every close.

## Dependency links

Build the dependency graph from the `Depends on:` lines. Rules at derivation time:

- Reference only `T-NNN`s that exist in the same backlog.
- **No cycles.** If two tickets each need the other, the contracts are under-decomposed — split one.
- Order the backlog so dependencies generally precede dependents (the implement stage waves on this
  order).
- **Cascade unblock on close** (carried into stage 5): when a ticket closes, walk its downstream
  dependents and, for any whose last blocker just cleared, remove the dependency / flip `blocked`→`open`.
  This is easy to forget; it is baked into the closure step and re-checked by the Part-B audit
  (dependency drift).

## Coverage check before handing off

Before returning, sanity-check that the backlog *covers the contracts*: every contract area with
implementable surface has at least one ticket, and every ticket cites a real contract clause. A
contract requirement with no ticket is a fidelity gap — file the ticket. This pre-flight makes the
`scope=pre-code` gate (Part B) more likely to pass first try.

---

# Part B — The tickets-audit sub-procedure (single home)

This is the **one** tickets-audit procedure for the whole pipeline. It takes a **`scope`** parameter
that selects *which tickets* are audited and *which checks* apply. All three scopes share the same
underlying check vocabulary (distilled below from the `tickets-audit` skill) and the same output
shape; they differ in the ticket set and the gate threshold.

| `scope` | Invoked at | Ticket set audited | Checks applied | Gate threshold |
|---|---|---|---|---|
| `pre-code` | Stage-4 gate (after derivation) | the full freshly-derived backlog | format · dependency sanity · fidelity-to-contracts **only** | no format / dependency / fidelity errors |
| `delta` | After each coding wave (stage 5) | the wave's tickets + tickets created during it + their **blast radius** | silently-completed · stale/now-irrelevant · status & dependency drift | no critical findings in the delta set (warnings logged, pipeline continues) |
| `full` | End of implementation (5→6 boundary) and after remediation (stage 7) | the whole backlog | whole-backlog version of the `delta` checks | no unresolved critical findings (else → RISK) |

**Why scope is matched to cost:** the flagship `tickets-audit` dimension — *codebase relevance* —
needs a codebase to read. At stage 4 no code exists, so `pre-code` runs only the cheap syntactic +
fidelity checks. Once code exists, the per-wave `delta` audit pays the codebase-reading cost on just
the wave's blast radius (not the whole backlog), and the two `full` sweeps are cheap once-per-boundary
insurance against accumulated drift the deltas missed.

**Output of every scope** is the same: a set of **close / flag / reorder actions** on the backlog,
written to a report and surfaced in the stage result's `gate.findings`. The audit **proposes**
actions; the orchestrator's improve loop (stage 4) or wave loop (stages 5/7) acts on them. As in the
source skill, the audit itself does not silently edit ticket bodies as its primary output — it
produces the action list. (At stage 4 the improve subagent then *applies* fixes and re-gates.)

## The check vocabulary (distilled from tickets-audit)

Six dimensions in the source skill. For one-shot they collapse to the four that matter for a
self-owned flat-file backlog, run cheapest-first:

### C1 — Format compliance *(pre-code, full)*
Audit against the **project schema in Part A**, not a generic checklist. Catch:
- a truly-missing concept (no Description / no Acceptance criteria / no Testing on a non-trivial
  ticket) — naming differences are *not* findings, only missing coverage;
- malformed acceptance criteria (not a checkbox list);
- status value outside `open`/`in-progress`/`blocked`/`closed` — read from the ticket's **in-place
  `Status:` line** (a closed ticket reads `closed (<7-char SHA>)` in place; the body is not relocated);
- duplicated or out-of-order `T-NNN` ids, id gaps;
- missing `Source contract` field (this also feeds C3).

### C2 — Dependency integrity *(pre-code, delta, full)*
Build the graph from `Depends on:` lines. Catch:
- refs to `T-NNN`s that don't exist;
- **cycles** (critical);
- `open` tickets whose listed dependencies are all already `closed` (now actually unblocked — should
  have been cascade-unblocked; this is *dependency drift*);
- `blocked` tickets whose blocker is `closed` (stale block);
- a dependent left blocking on a ticket the wave just closed (delta-scope drift).

### C3 — Fidelity to contracts *(pre-code; re-checked in full)*
The pre-code analogue of codebase-relevance, but reading *contracts* instead of code (no code exists
yet at stage 4). For each ticket:
- the `Source contract` clause **exists** in `docs/architecture/**` and actually describes the work
  the ticket claims to implement (not a vague or wrong cite);
- conversely, scan the contracts for **uncovered implementable requirements** — a contract clause with
  no ticket is a fidelity gap (propose: file a ticket);
- acceptance criteria are *traceable to* the cited clause (a criterion with no basis in any contract
  is scope invention — flag it).

### C4 — Codebase relevance *(delta, full — NOT pre-code)*
The flagship dimension, run only once code exists. **Per ticket in scope:**
1. Read Description + Acceptance criteria; identify the **artifacts** it touches (file paths, modules,
   routes, types, functions, env vars, UI surfaces, data fields).
2. Check each artifact's current state via Grep / Glob / Read: does it still exist? has its shape
   changed enough that the ticket no longer applies?
3. Read `git log` since the ticket/​wave for commits touching those paths; skim the diffs.
4. For each acceptance criterion, judge whether current code satisfies it — **cite specific files,
   lines, and commits** (vague "looks done" never counts).
5. Land on exactly one verdict:

| Verdict | Meaning | Action |
|---|---|---|
| `still-relevant` | work still needed; criteria not yet satisfied | leave open |
| `silently-completed` | code shows criteria met but ticket not `closed` | **close** (critical if still `in-progress`/`open`) |
| `partially-completed` | some criteria done, others remain | note which; keep open, trim done criteria |
| `stale` | the feature/module/path it references no longer exists or changed shape so the ticket is obsolete | **flag for close as obsolete** |
| `inconclusive` | can't decide from code alone | flag for human with the specific question |

This is where the per-wave `delta` audit earns its keep: it catches **a wave silently completing or
obsoleting a not-yet-touched ticket** without rescanning the whole backlog.

*(The source skill's dimension 6 — cross-ticket duplication — is largely subsumed here: in a
fresh single-run backlog, duplicates are rare. In a `full` sweep, if two `open` tickets in the same
Area cover the same change and one's work shipped under a now-`closed` ticket, treat the active one as
`silently-completed` (C4). Skip dedicated duplicate-hunting unless the `full` backlog is large.)*

## Blast radius — how the `delta` ticket set is computed (concrete)

`scope=delta` audits the union of three sets, computed mechanically from data the wave already
produced — no judgment needed to *select* the set (judgment is spent only on auditing it):

1. **Executed set `E`** — the ticket ids the wave just worked (the wave plan lists them; equivalently,
   tickets whose status the wave moved to `in-progress`/`closed`). **`E` is the set of tickets the
   wave planned/closed — tracked by the wave loop / orchestrator — NOT derived 1:1 from the wave's
   commit count.** A single commit may close several tightly-coupled tickets (`06-coding-run.md` §3.2),
   so commit count is not a proxy for ticket count; using the planned/closed set keeps a shared commit
   from corrupting the delta-audit scope. (The file-overlap part of the blast radius below still uses
   `git diff`; the **ticket** part uses this planned/closed set.)
2. **Created set `N`** — tickets *filed during* the wave (e.g. follow-ups the wave discovered). Their
   ids are greater than the max id that existed when the wave started; the orchestrator records the
   pre-wave high-water mark, so `N` = ids allocated this wave.
3. **Blast radius `BR`** — downstream tickets impacted by the wave, computed from **two edges**:
   - **Dependency edges (from `docs/TICKETS.md`):** any ticket whose `Depends on:` list names a member
     of `E ∪ N`. Take the *transitive* downstream closure over `Depends on` edges (a dependent of a
     dependent is also in `BR`), because closing/obsoleting a ticket can cascade.
   - **File-overlap edges (from the wave's commits):** collect the set of file paths changed by the
     wave's commits (`git diff --name-only <wave-base>..HEAD`, where `<wave-base>` is the commit the
     wave branched from — the orchestrator records it). Any *other* ticket whose body (Description /
     Acceptance / Testing / Area) references one of those paths/modules — or which touches the same
     module by Area — is in `BR`. This catches a wave that changed a file out from under an
     untouched ticket even when there is no explicit dependency edge.

   `BR = dependency-closure(E ∪ N)  ∪  file-overlap(commit-touched-paths)`.

The audited set for `delta` is **`E ∪ N ∪ BR`**. Everything outside it is intentionally **not**
audited this wave (that is what makes delta cheap); the periodic `full` sweep is the safety net for
drift the deltas didn't reach.

## Severity (shared across scopes)

| Severity | Use for |
|---|---|
| **Critical** | dependency cycle; dangling dep ref; a ticket citing a contract clause / feature / module that doesn't exist; a `silently-completed` ticket still labeled active; (pre-code) a fidelity gap where a contract requirement has no ticket |
| **Warning** | format violations that block the parser; `in-progress` ticket with no commit/activity in the wave; vague acceptance criteria on a ticket queued for the next wave; stale `blocked` whose blocker is closed |
| **Notice** | minor format drift; missing Testing detail; `inconclusive` codebase-relevance verdicts |

Bias toward fewer high-severity items — a report with 40 "criticals" is unreadable. Critical findings
must be **high confidence**; if unsure, downgrade severity.

## Gate semantics per scope

- **`pre-code` (stage-4 gate):** **fails** on *any* format, dependency, or fidelity error (C1–C3).
  On failure the orchestrator dispatches an improve subagent with the findings, which fixes the
  backlog, then re-gates (up to `budget.max_gate_retries`, default 3). Still failing after the budget
  → stage `flagged`, a RISK is logged. C4 is **not** run here.
- **`delta` (per wave):** **fails the wave** on a *critical* finding in the delta set (e.g. the wave
  silently obsoleted a downstream ticket and left it open). The wave loop reconciles: close/flag the
  ticket, fix the drift, then proceed to the next wave. Warnings/notices are logged and the pipeline
  continues — they don't block the wave.
- **`full` (boundary sweeps):** any **unresolved critical** after the wave/remediation work becomes a
  **RISK** (logged by the orchestrator to `DECISIONS.md` → Risks) rather than halting — consistent
  with the proceed-with-flag policy. Warnings/notices inform but don't block the boundary.

## Output: the action list + report

Every scope produces **close / flag / reorder actions** on the backlog:

- **Close** — `silently-completed` and obviously-`stale` tickets (with the evidence cite / commit SHA).
- **Flag** — `inconclusive` (needs human), `partially-completed` (trim criteria), content-quality and
  format issues, dependency drift (cascade-unblock that was missed).
- **Reorder** — dependency-ordering fixes so dependents follow dependencies (feeds the next wave's
  plan); promote newly-unblocked `blocked`→`open`.

Write a report to **`docs/audits/tickets-audit-YYYY-MM-DD.md`** (use the run date; if the file exists,
append `-2`, `-3` — never overwrite). The report shape (distilled from the source skill's template):

```markdown
# Tickets Audit — YYYY-MM-DD  (scope: pre-code | delta | full)

## Summary
- Source: docs/TICKETS.md
- Scope & set audited: <pre-code: full backlog | delta: E∪N∪BR = T-… | full: whole backlog>
- Tickets audited: N open, M closed
- Findings: X critical, Y warning, Z notice
- Top recommended actions (ranked by confidence × impact): 1… 2… 3…

## Findings by severity
### Critical
### Warning
### Notice

## Findings by ticket
<one block per flagged ticket: status, dimensions flagged, evidence (file:line / commit / contract
clause), recommended action (close/flag/reorder), confidence>

## Non-discriminating dimensions
<dimensions where every audited ticket passed — shows what was checked>

## Out-of-scope observations
<anything noticed but outside the audit dimensions — surface, don't act>
```

Conventions carried from the source skill: **evidence over assertion** (every finding cites a file,
line, commit, contract clause, or ticket field); **inconclusive is a real answer** (frame the question
for the human, don't guess); **stay in scope** (code bugs noticed in passing go in *Out-of-scope
observations*, not as ticket findings); confidence is explicit (`high`/`medium`/`low`).

Then surface the findings/actions in the stage result's `gate.findings` so the orchestrator can drive
the improve/wave loop. The audit reports and recommends; the orchestrator's loop (or the human, for
`inconclusive`) decides and acts.
