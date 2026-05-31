# one-shot — Design Spec

> **Status:** Draft for review · **Date:** 2026-05-30
> A self-contained, shareable skill that takes a one-line concept and autonomously runs the full
> project lifecycle to an audited, building, test-green codebase — resuming if interrupted, and
> parking every human-only decision instead of stopping.

---

## 1. Overview

`one-shot` is an orchestration skill. Given a concept ("a podcast hosting platform", "an internal
expense tool for field techs"), it drives the entire pre-launch lifecycle without human
intervention:

```
concept → PRD → stack/infra → contracts → tickets → implementation → code audit → remediation → done
```

Each producing stage is followed by a **quality gate** (judge or audit) with a bounded auto-improve
loop. Decisions that genuinely require a human (branding, pricing, account creation, deploy) are
**deferred** — either a sensible placeholder is chosen and logged, or the action is queued as
blocked and never attempted. The run is **resumable**: state lives in a file on disk, so an
interrupted run picks up at the first incomplete stage.

It is designed to be **shared as its own repo** under the **PolyForm Shield 1.0.0** license, usable
by anyone whose assistant supports skills + subagents — no dependency on the author's private setup.

---

## 2. Goals & non-goals

### Goals
- One command, one concept → a working, self-audited codebase, unattended.
- **Never stop** for a human mid-run; defer instead (placeholder + ledger, or blocked-queue).
- **Self-contained**: no runtime dependency on other skills; procedures distilled into this repo.
- **Portable**: subagent-driven, works anywhere the Task/subagent tool exists.
- **Resumable**: survive interruption and context limits via on-disk run-state.
- **Safe by default**: never creates accounts, spends money, handles secrets, or deploys.

### Non-goals (v1)
- Actual deployment, account provisioning, domain/secret handling (always deferred/blocked).
- Multi-project or monorepo-of-services orchestration (one project per run).
- Non-git version control.
- Languages/stacks the implementation stage can't realistically handle unattended.
- Replacing the author's standalone skills — this distills them, it doesn't supersede them.

---

## 3. Locked design decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Relationship to existing skills | **Self-contained mega-skill** | Robust to drift; a no-stop pipeline can't depend on 5 skills that might prompt or change. Built by *distilling* the author's skills, not inventing. |
| Endpoint | **Audited & remediated to green** | Full chain through codebase-audit + remediation until build/tests/CI pass. Deploy/accounts/secrets deferred. |
| Execution engine | **Subagent-driven, portable** | Each stage runs in a fresh subagent; orchestrator stays lean; run-state on disk for resume. Works anywhere (like codebase-audit), unlike the Workflow tool. |
| Gate failure policy | **Retry N (=3), then proceed-with-flag** | Honors "never stop"; logs unresolved issues to DECISIONS.md RISKS. Only a fatal block (e.g. code that cannot build at all) halts. |
| Distribution | **Own repo, PolyForm Shield 1.0.0, `LICENSE.md`** | Matches the codebase-audit skill exactly. |

---

## 4. Repo structure

```
one-shot/
├── LICENSE.md              # PolyForm Shield License 1.0.0
├── README.md               # pitch, install, usage, pipeline diagram, safety/deferral model
├── CHANGELOG.md            # version history
├── VERSION                 # semver string
├── SKILL.md                # the orchestrator: stage sequence, engine, state, gates, stop rules
├── commands/
│   └── one-shot.md         # slash-command entry point (/one-shot "<concept>" [target-dir])
├── references/
│   ├── 00-orchestration.md # run loop, run-state schema, resume logic, gate policy, budget
│   ├── 01-prd.md           # distilled PRD procedure + quality rubric
│   ├── 02-stack-infra.md   # NEW: stack/infra/VENDOR selection (preferences + merit criteria + abstraction)
│   ├── 03-contracts.md     # distilled kickstart: contract dimensions + templates
│   ├── 04-contracts-audit.md  # distilled contracts-audit + security-design review
│   ├── 04b-design.md       # NEW: conditional design stage — design system, UX flows, aesthetic direction
│   ├── 05-tickets.md       # ticket derivation from contracts + tickets-audit checks
│   ├── 06-coding-run.md    # distilled coding-run wave logic
│   ├── 07-codebase-audit.md   # distilled 27-dimension audit + remediation-ticket format
│   └── 08-decisions-ledger.md # DECISIONS.md spec: deferrable vs blocked taxonomy, placeholder convention
└── assets/templates/       # contract template, TICKETS.md, DECISIONS.md, run-state.json, LOGBOOK.md
```

Each `references/` file carries a **"Distilled from"** header naming the source skill and a
**"Re-sync when"** note, so the author knows what to refresh when a source skill improves.

---

## 5. The pipeline

The producing stage writes artifacts into the target project; the gate scores/audits them; on
failure the improve loop runs up to N times, then proceeds-with-flag.

| # | Stage | Producer (distilled from) | Gate | Key artifacts |
|---|-------|---------------------------|------|---------------|
| 0 | **Init** | orchestrator | — | target dir, `git init`, `.one-shot/run-state.json`, `DECISIONS.md` |
| 1 | **PRD** | `prd` skill (autonomous) | PRD quality judge (10-dim rubric) | `docs/architecture/01-product/{definition,roadmap,market-analysis}.md` |
| 2 | **Stack, infra & vendors** | NEW | stack-fit / cost / license + vendor-selection audit | `docs/STACK.md`, `docs/architecture/adr/*` |
| 3 | **Contracts** | `kickstart` (autonomous) | contracts-audit + security-design review | `docs/architecture/**` *(excludes 01-product + adr — pre-owned)*, `AGENTS.md`, `CLAUDE.md`, `docs/TICKETS.md`, `docs/LOGBOOK.md` |
| 4 | **Design** *(conditional — UI projects only)* | NEW (frontend-design, web-design-guidelines, tailwind-design-system, composition-patterns) | design/UX review | `docs/architecture/04-design-system/*` (tokens, components), UX flows, aesthetic-direction ADR |
| 5 | **Derive tickets** | tickets-and-logbook | tickets-audit — *pre-code scope*: format, dependency sanity, contract fidelity | implementation tickets in `docs/TICKETS.md` |
| 6 | **Implement** | `coding-run` (multi-wave) | build + tests/CI green **+ tickets-audit re-sync between waves** | source code, per-ticket commits |
| 7 | **Code audit** | `codebase-audit` (27 dims) | — (produces findings) | `docs/audits/**`, remediation tickets |
| 8 | **Remediate** | `coding-run` on remediation tickets | re-audit until clean or N | fixes, commits |
| 9 | **Finish** | orchestrator | — | final report, DECISIONS.md queue, LOGBOOK summary |

**Vendor selection (no baked-in favoritism).** Stage 2 chooses third-party vendors (payments, auth,
email/SMS, DB, blob storage, search, analytics…) by **merit, not default**, in three layers:
1. an *optional* preferences/constraints input the run honors if present — pinned vendors, region /
   data-residency, open-source/self-hostable bias, budget ceiling, "avoid X" — and decides
   autonomously if absent (no stop);
2. **criteria-driven selection** per capability — enumerate 2–3 real candidates and pick on
   **fit → lowest MVP-scale cost → easiest infra**, plus regional fit and license/lock-in, recording
   the comparison in an ADR as an overridable `[[DECISION]]`;
3. **abstraction layers** (ports/adapters) for replaceable vendors (PaymentProvider, Mailer,
   AuthProvider, BlobStore…) wired by config, so a choice is reversible without a rewrite.

Cloudflare is a frequent winner on cost/ease for the infra layer but must *win* the comparison, not
be assumed. Lock-in is allowed when it's genuinely best — but it's then a logged, reasoned decision,
not an accident.

**Design stage (conditional).** A distinct stage between Contracts and Derive-tickets, run only when
the project has a UI surface (web/mobile); skipped for CLI/API/library projects (marked `done` with
`notes: "skipped — no UI surface"`). It produces an **aesthetic direction** (distinctive, not
generic-AI — from `frontend-design`), a **design system** (tokens, type scale, color, spacing,
component specs — from `web-design-guidelines` / `tailwind-design-system` / `composition-patterns`),
and **UX flows** for the PRD's key use cases — all as code/specs, not image mockups (there's no human
to approve mockups, and the code is the realization). Gated by a design/UX review (distinctive?
usable? accessible? consistent?). Tickets and implementation then build *to* the design system rather
than improvising, keeping the UI coherent across waves.

**PRD↔kickstart division (hard ownership boundary — no overlap):** the PRD stage is the *sole* owner
of `docs/architecture/01-product/*` (definition.md, roadmap.md, market-analysis.md). It does PRD work
and only PRD work — but it does it by combining the **strongest aspects of both skills**: `prd`'s
research-by-default, 10-dimension quality rubric, autonomous assumptions, and consistency sweep,
*expressed in* `kickstart`'s rigorous contract format (status header → numbered sections → files index
→ open questions → cross-links, with a review ticket). So the product contracts are both research-rich
and format-consistent with the rest of the architecture tree. Stage 2 likewise solely owns
`docs/STACK.md` + `docs/architecture/adr/*`. By the time `kickstart` runs (stage 3), those artifacts
already exist: it treats `01-product/*`, `STACK.md`, and the ADRs as **pre-owned, fixed inputs** — it
references and builds on them and **never re-drafts them or flags them as gaps**. kickstart draws the
*remaining* contracts (02-system, 03-data, design, surface, compliance, observability) + the
operational substrate (AGENTS.md, CLAUDE.md, TICKETS.md, LOGBOOK.md). No "detect and draft around"
fuzziness — a clean line of ownership.

**Tickets-audit cadence (scope matched to cost):** the highest-value tickets-audit checks compare
tickets against a *codebase*, which doesn't exist at derivation time — so the audit runs at several
points, each scoped to what's worth checking there:
- **At derivation (stage 4):** format, dependency sanity, and fidelity-to-contracts only (no code
  yet).
- **After each coding wave (stage 5) — delta + blast radius:** audit only the tickets executed in
  that wave, tickets created during it, and their *blast radius* — downstream tickets that depend on
  this wave's work or touch the same files/modules. This catches a wave silently completing or
  obsoleting a not-yet-touched ticket, without rescanning the whole backlog. Runs before the next
  wave plans. A full-backlog audit every wave was rejected as too costly.
- **Once at end of implementation (stage 5→6 boundary) and after remediation (stage 7) — full
  backlog sweep:** cheap insurance that runs once at each boundary to catch accumulated drift the
  per-wave deltas missed, before/after the code audit.

Stage 5 is therefore a loop:
`plan wave → implement + commit → build/test gate → wave review (code + security + contracts-scoped)
→ remediate → tickets-audit (delta + blast radius) → next wave`, until no open implementation
tickets remain — then one full-backlog tickets-audit before stage 6. The tickets-audit procedure has
one home (`references/05-tickets.md`); the stage-4 gate, the per-wave delta, and the full sweeps all
invoke it with a scope parameter.

**Audit layering (light-continuous vs. heavy-comprehensive):** coding-run's own wave loop already
runs a *light* per-wave review on each wave's diff — `code-review` (correctness/bugs/drift) +
`security-review` (OWASP/authz/secrets/injection) + a scoped `contracts-audit` on touched contracts —
followed by remediation, before the wave's tickets-audit delta. The mega-skill **preserves this as
the continuous correctness/security layer**; it is not something new to invent. The heavy
`codebase-audit` (stage 6) is the *comprehensive* 27-dimension backstop that runs once on
already-reviewed code — complementary, not a duplicate. **Self-containment consequence:** because
`code-review` and `security-review` are themselves separate skills that coding-run *calls*, the
self-contained mega-skill must distill their essentials into `references/06-coding-run.md` (a lighter
subset of what `07-codebase-audit.md` covers comprehensively) rather than depend on those skills
being installed.

---

## 6. Execution engine

### 6.1 Orchestration loop
The skill, invoked via `/one-shot "<concept>" [target-dir]`, runs this loop in the main context:

1. Load or create `.one-shot/run-state.json`.
2. Find the first stage whose status is not `done`/`flagged`.
3. Dispatch that stage to a **fresh subagent**, pointed at its `references/` procedure, with the
   target dir and the relevant prior artifacts named in the prompt.
4. Read the subagent's structured result; write artifacts list + status into run-state.
5. If the stage has a gate: dispatch gate subagent(s) (parallel where independent). If below
   threshold, dispatch an improve subagent and re-gate, up to N times; then `proceed-with-flag`.
6. Update run-state; loop to step 2 until all stages `done`/`flagged`, then run Finish.

The orchestrator stays lean because each stage's heavy work happens in a subagent with its own
context — this is what lets a large project run without exhausting the main context window.

### 6.2 `run-state.json` schema
```json
{
  "schema_version": 1,
  "concept": "<one-line concept>",
  "target_dir": "<absolute path>",
  "current_stage": "contracts",
  "budget": { "max_gate_retries": 3 },
  "stages": {
    "init":        { "status": "done" },
    "prd":         { "status": "done", "gate": { "score": 4.6, "threshold": 4.0, "iterations": 1, "passed": true }, "artifacts": ["docs/architecture/01-product/definition.md", "..."] },
    "stack_infra": { "status": "done", "gate": { "passed": true, "iterations": 2 }, "artifacts": ["docs/STACK.md"] },
    "contracts":   { "status": "in_progress" },
    "design":      { "status": "pending" },
    "tickets":     { "status": "pending" },
    "implement":   { "status": "pending" },
    "code_audit":  { "status": "pending" },
    "remediate":   { "status": "pending" },
    "finish":      { "status": "pending" }
  },
  "flags": [
    { "id": "R-001", "stage": "code_audit", "issue": "2 medium a11y findings unresolved after 3 passes", "severity": "medium", "logged_to": "DECISIONS.md#risks" }
  ]
}
```
**Status enum:** `pending` · `in_progress` · `done` · `flagged` (proceeded with a logged risk) ·
`blocked` (fatal, halted). **Resume rule:** re-running re-enters at the first stage not
`done`/`flagged`; an `in_progress` stage is restarted cleanly (its partial artifacts are
overwritten, not appended).

### 6.3 Gate policy
- Each gate has an explicit **threshold** (e.g. PRD judge mean ≥ 4.0/5; contracts-audit = zero
  high-severity findings; codebase-audit = zero critical/high).
- On miss: dispatch an improve subagent with the gate's specific findings, re-gate. Up to
  `max_gate_retries` (default 3).
- Still missing after N → status `flagged`, issue appended to `DECISIONS.md` RISKS, pipeline
  continues. The final report lists every flag.
- A **fatal** block (build impossible, a stage's prerequisite artifact absent) → status `blocked`,
  run halts with a clear report. This is the only non-stop exception.

---

## 7. Safety & deferral model

The heart of "human-decision agnostic." Every decision the pipeline encounters is classified:

### 7.1 Deferrable → choose placeholder, log, continue
Branding/product name, marketing copy, visual-design specifics, pricing values, seed/sample data,
non-critical config defaults, and any choice between options that are equivalent for an MVP.
The pipeline picks a sensible default, marks it inline with a **greppable token**
`[[DECISION D-NNN: <short> ]]`, and records it in `DECISIONS.md`.

### 7.2 Blocked → never attempt, queue for human
Account creation, payment/billing, domain purchase, real secrets/API keys/tokens, production
deploy, sending real email/messages, modifying access controls — anything irreversible, money-
spending, or credential-requiring. Logged as `BLOCKED` with exact instructions for the human; the
inline reference token is `[[BLOCKED B-NNN]]`. **This mirrors the assistant's immutable safety
rules**, which is also why the shared skill is safe for anyone to run.

### 7.3 `DECISIONS.md` format
```markdown
# Decisions & Deferred Items

## Deferred — placeholder chosen, needs human ratification
| ID | Decision | Placeholder used | Where used | Rationale |
|----|----------|------------------|------------|-----------|
| D-001 | Product name | "TimeTrace" | definition.md, package.json | needs branding |

## Blocked — NOT attempted, requires human action
| ID | Action | Why blocked | What the human must do |
|----|--------|-------------|------------------------|
| B-001 | Deploy to Cloudflare | needs CF account + auth | `wrangler login`, then `npm run deploy` |

## Risks — gate did not meet bar after N retries
| ID | Stage | Issue | Severity |
|----|-------|-------|----------|
| R-001 | codebase-audit | 2 medium a11y findings unresolved | medium |
```

---

## 8. The new component — stack, infra & vendors (stage 2)

Net-new logic (everything else is distilled). This is where the **no-baked-in-favoritism** vendor
model lives.

**Procedure:**
1. **Extract technical drivers** from the PRD: surfaces (web/mobile/API/CLI), scale, data shape,
   realtime, auth, compliance, budget ceiling. Also read any optional preferences/constraints the
   run was given (pinned vendors, region/data-residency, open-source bias, "avoid X").
2. **Choose the infra/compute/storage layer.** Cloudflare is a strong candidate where it fits
   (Pages/Workers, D1, KV, R2, Durable Objects, Queues, Workers AI) — but it must *win* on cost/ease,
   not be assumed. Choose alternatives where CF doesn't fit (heavy relational → Postgres; native
   mobile → Swift/Kotlin; ML-heavy → Python).
3. **Select third-party vendors by merit, not default** (payments, auth, email/SMS, DB, blob storage,
   search, analytics…). Per capability: honor any pinned preference; else enumerate 2–3 real
   candidates and pick on **fit → lowest MVP-scale cost → easiest infra**, plus regional fit and
   license/lock-in. Record the comparison in an ADR as an overridable `[[DECISION]]`. No automatic
   Stripe-over-others / Neon-over-Supabase / WorkOS-over-Clerk / Resend-over-Postmark favoritism.
4. **Add abstraction layers for replaceable vendors** (PaymentProvider, Mailer, AuthProvider,
   BlobStore…) wired by config, so a vendor choice is reversible without a rewrite. Pragmatic —
   classic swappable services always; a deeply-integrated DB may not be worth fully abstracting.
5. **Select languages/frameworks** by fit (e.g. Next.js on Pages, Hono on Workers); bias to one
   language where reasonable.
6. **Choose dependencies license-aware:** record each dependency's license; flag GPL/AGPL/SSPL/
   commercial; prefer permissive (MIT/Apache-2.0/BSD/ISC). A product meant to ship must not inherit a
   license landmine.
7. **Optimize for ~$0 MVP cost:** free tiers + scale-to-zero; note the **cost cliffs** (scale at
   which each service starts to bill).
8. **Output** `docs/STACK.md` + one ADR per major locked decision (stack and each vendor), with
   pricing/limits **live-verified** (fetch current vendor pages, cite + date) — the same
   anti-staleness discipline built into the `prd` research mode.

**Gate (stack-fit / cost / license / vendor audit):** Does the stack satisfy every PRD requirement?
Was each vendor chosen on merit (fit/cost/ease) with the comparison recorded, honoring stated
preferences? Any license that blocks distribution? Any cost cliff at MVP scale? Any materially
simpler/cheaper option overlooked? Are replaceable vendors behind an abstraction? Findings feed the
improve loop.

---

## 9. Distillation map (what to build from)

| Reference | Distilled from | Re-sync when |
|-----------|----------------|--------------|
| `01-prd.md` | author's `prd` skill (SKILL.md + research-mode.md + quality-rubric) **+ `kickstart`'s contract format/template** (product contracts must match the architecture-tree format) | prd or kickstart format changes |
| `02-stack-infra.md` | **new** — stack/infra + merit-based vendor selection + abstraction (may borrow from `stack-fit-audit`) | — |
| `03-contracts.md` | `kickstart` (contract-template, contract-dimensions, bootstrap-files) | kickstart changes |
| `04-contracts-audit.md` | `contracts-audit` skill | contracts-audit changes |
| `04b-design.md` | **new** — `frontend-design` + `web-design-guidelines` + `tailwind-design-system` + `composition-patterns` (+ `usability-is-existence`, `frontend-ux-audit` for the gate) | any of those change |
| `05-tickets.md` | `tickets-and-logbook` + `tickets-audit` | either changes |
| `06-coding-run.md` | `/coding-run` command **+ `code-review` + `security-review` skills** (distill the wave-review essentials it invokes, for self-containment) | coding-run, code-review, or security-review change |
| `07-codebase-audit.md` | `codebase-audit` skill (S:/agents/skills/codebase-audit) | codebase-audit changes |

---

## 10. Defaults (overridable)

- **Name:** `one-shot`
- **License:** PolyForm Shield 1.0.0 (`LICENSE.md`)
- **Gate retry cap N:** 3
- **Target dir:** new subdirectory named from the concept slug, `git init`'d; override with an arg.

---

## 11. Success criteria

Given a one-line concept and nothing else, a single run produces — in a fresh git repo — a codebase
that **builds and passes its own tests/CI**, accompanied by a research-backed PRD, audited
architecture contracts, audited tickets, a development logbook, and a `DECISIONS.md` enumerating
every deferred and blocked decision. The run **never attempted a blocked action**, is **resumable**
if interrupted, and ends with a report that honestly lists what met bar and what was flagged.

---

## 12. Open knobs deferred to the implementation plan
- Exact per-gate thresholds (PRD judge ≥ 4.0 is a starting point; tune with eval data).
- Whether stage 6 (codebase-audit) reuses the full 27-dimension sweep or a cost-scaled subset for
  small MVPs.
- The structured-result schema each stage subagent returns to the orchestrator.
