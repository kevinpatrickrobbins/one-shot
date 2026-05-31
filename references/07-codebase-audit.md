# Codebase Audit (stage 7)

> Distilled from: the codebase-audit skill (S:/agents/skills/codebase-audit). Re-sync when: codebase-audit changes.

This is stage 7 of the `one-shot` pipeline — the comprehensive **codebase audit**. It runs once on
already-implemented, already-wave-reviewed code (stage 6 output) and produces two things: a **findings
report** under `docs/audits/**`, and a set of **remediation tickets** appended to `docs/TICKETS.md`.
Those tickets feed **stage 8 (remediate)**, which runs the coding engine on them and re-audits until
zero critical/high (or the cycle budget is hit). Everything the auditor needs is distilled into this
file; do **not** call the `codebase-audit` skill at runtime.

The audit is read-only with respect to product code: **the auditor reports; it never edits code.** Its
only writes are the audit documents and the remediation tickets. Fixing is stage 8's job.

---

## Autonomous / no-stop contract

This stage never pauses to ask the human. Unlike most stages it has **no pass/fail gate of its own** —
per `00-orchestration.md` §6, stage 7 *produces findings* and the pass/fail decision lives at stage 8
(remediate → re-audit until zero critical/high or `budget.max_remediation_cycles` exhausted, then
remaining findings → RISKs). So there is no improve-loop here and nothing to defer as a gate failure.

Two deferral cases still arise while auditing, handled via the ledger (`08-decisions-ledger.md`) — the
auditor *proposes*, the orchestrator owns final `D-`/`B-` numbering:

- A finding whose only sensible fix is a human-only action (provision an account, buy a domain, set a
  real secret, change production access controls, run a real-device/penetration test) → the
  remediation ticket carries an inline `[[BLOCKED B-NNN]]` token and the auditor proposes it as a
  blocked decision; stage 8 will *not* attempt it.
- A finding where the fix needs a genuinely human judgement an MVP can stub (a copy string, a sample
  data shape) → inline `[[DECISION D-NNN: <short> ]]` and propose it deferred.

`status` is almost always `done` (or `done_with_concerns` if discovery fell back broadly, see below).
`needs_context` only if a prerequisite artifact (the code, `docs/STACK.md`) is missing; `blocked` only
if there is genuinely no code to audit.

### Stage result the subagent returns

At the end of the stage the subagent returns **exactly this JSON object and nothing else**:

```json
{
  "stage": "code_audit",
  "status": "done",
  "artifacts": [
    "docs/audits/findings.md",
    "docs/audits/security-audit.md",
    "docs/audits/dependencies-audit.md",
    "docs/audits/testing-audit.md",
    "docs/audits/architecture-audit.md",
    "docs/TICKETS.md"
  ],
  "gate": { "ran": false, "note": "stage 7 produces findings; pass/fail is enforced at stage 8" },
  "decisions": [
    { "id": "B-004", "type": "blocked", "summary": "rotate leaked Stripe key — needs real secret + dashboard access" }
  ],
  "notes": "Ran 11 of 27 dimensions (4 CORE + web-UI + SaaS conditionals); filed 14 remediation tickets (2 critical, 5 high, 7 medium/low)."
}
```

- `gate.ran` is **`false`** for this stage — it is the one producing stage with no self-gate (the
  remediate stage holds the gate). Include the `note` so the orchestrator records why.
- `artifacts` lists the audit docs written plus `docs/TICKETS.md` (the remediation tickets land there).
- `decisions` carries any blocked/deferred items the remediation tickets imply.
- `notes` states which dimensions ran and the filed-ticket count by severity — this is the audit's
  one-line summary for the logbook.

---

## How stage 7 layers on the per-wave reviews (NOT a duplicate)

Stage 6 (`06-coding-run.md`) already runs a **light, continuous** review on *each wave's diff*:
`code-review` (correctness / bugs / contract drift) + `security-review` essentials (OWASP / authz /
secrets / injection) + a scoped `contracts-audit` on the touched contracts, followed by per-wave
remediation. That is the **continuous correctness/security layer**, scoped to the delta.

**This stage is the comprehensive backstop.** It runs **once, on the whole codebase, after all waves
are reviewed and green** — a 27-dimension sweep that the per-wave reviews deliberately do not attempt
(they would be far too expensive per wave). The two are **complementary, not redundant**:

| | Per-wave review (stage 6) | Codebase audit (stage 7) |
|---|---|---|
| **Cadence** | every wave | once, after implementation |
| **Scope** | that wave's diff (+ blast radius) | the whole repository |
| **Breadth** | correctness + security + touched-contracts only | all applicable dimensions of the 27 |
| **Output** | inline fixes before the wave closes | findings report + remediation tickets for stage 8 |

So when this stage finds a security issue, that does **not** mean stage 6 failed — stage 6 catches
per-diff regressions; stage 7 catches whole-system, cross-cutting, and breadth dimensions (privacy,
a11y, cost, SEO, sector compliance, product gaps, …) that a per-diff review never sees. State this in
the report's preamble so the reader understands the layering.

---

## The 27-dimension sweep

The source skill defines 27 audit dimensions, grouped by theme. The numbers are the source's catalog
module numbers (stable references; cite findings as `Module NN (Name)`). Synthesis modules (00.x) are
deliverable-assembly steps, not investigative dimensions.

**Foundation**
- **01 — System Architecture** — current-state snapshot: stack, entry points, data layer, deploy
  target, env config. Consumed by every later dimension; produces no findings itself.
- **01.5 — Stack-Specific Brief** — compiled at audit-time: vendor-specific gotchas (auth/secret/
  webhook quirks, free-tier cliffs, runtime+DB-driver interactions) that calibrate the finding
  dimensions below. Input, not findings.

**Compliance (legal-risk-bearing)**
- **02 — Security** — vulnerabilities, attack surface, authn≠authz, secrets, injection, OWASP Top 10.
- **03 — Privacy & Data Protection** — GDPR / CCPA / PIPEDA / PIPL / LGPD; data inventory, consent,
  retention, cross-border transfer, subject-rights.
- **04 — Accessibility** — WCAG 2.1/2.2 AA, ADA, AODA, EAA. *(conditional — web/mobile UI only)*
- **22 — Sector Compliance** — HIPAA, PCI DSS, SOC 2, ISO 27001, FedRAMP, COPPA, FERPA, GLBA (and via
  the source's readiness lane: Quebec Law 25, CASL, NIS2, DORA, EU AI Act, Canadian provincial
  health). *(conditional — only when the PRD implies regulated data / a regulated sector)*

**Quality (engineering integrity)**
- **05 — Architecture Integrity** — coupling, layering, boundaries, technical debt.
- **06 — Testing & Quality** — coverage, test pyramid, flakiness, critical-path coverage.
- **07 — Documentation & Onboarding** — README, ADRs, runbooks, can-a-new-dev-onboard.
- **08 — Dependencies & Supply Chain** — CVEs, EOL runtimes, outdated/abandoned deps, SBOM, license
  landmines.

**Performance**
- **09 — Performance & Scalability** — DB/query patterns, N+1, indexing, scale ceilings.
- **10 — Speed (perceived)** — Core Web Vitals, bundle size, perceived latency. *(conditional — UI)*
- **11 — Serverless DB & Cold-Start** — edge/serverless + connection-limited DB interactions.
  *(conditional — serverless/edge stack with a connection-limited DB)*

**Operations**
- **12 — DevOps / Deployment** — CI/CD, deploy plan, rollback, observability, IaC.
- **13 — Cost Analysis & Right-Sizing** — spend vs workload fitness, free-tier cliffs, over-provision.
- **14 — Engineering Practice** — PR / release / on-call / repo health (calibrated to team size —
  solo-dev projects are *not* dinged for lacking PR review).

**Product**
- **15 — UX** — heuristic UX review of the key flows. *(conditional — UI)*
- **16 — Product Gap Analysis** — production-readiness gaps; known-incomplete features users will hit.
- **17 — Frontend Modernization** — modern CSS/JS/framework features, Baseline state. *(conditional — UI)*
- **20 — i18n & l10n** — internationalization & localization readiness. *(conditional — UI with i18n
  need)*
- **21 — SEO & Discoverability** — metadata, structured data, crawlability, AI-search citation.
  *(conditional — public-facing web UI)*

**Domain-conditional**
- **18 — AI / ML** — prompt-injection, model/version currency, cost, eval harness, PII-in-prompts.
  *(conditional — only when LLM/ML SDKs are present in the stack)*
- **19 — Product-Type platform idioms** — dispatcher: detects the product type(s) and checks
  platform-specific idioms. *(conditional — runs the matching sub-playbook per detected type)*
  Detected types and their tells:

  | Product type | Detection tell |
  |---|---|
  | iOS native | `*.xcodeproj`, `Package.swift`, `Info.plist`, `*.swift` |
  | Android native | `build.gradle*`, `AndroidManifest.xml`, `*.kt`/`*.java` under `app/src/main/` |
  | React Native (bare) | `react-native` dep; `ios/`+`android/` siblings; `metro.config.js` |
  | Expo | `expo` dep; `app.json` / `app.config.{js,ts}` with `expo:` key |
  | Flutter | `pubspec.yaml`; `*.dart`; Flutter SDK refs |
  | Electron | `electron`/`electron-builder` dep; `BrowserWindow` in main |
  | Browser extension | `manifest.json` with `manifest_version`; `background`/`content_scripts` |
  | PWA | `manifest.webmanifest`; service-worker registration |
  | SaaS multi-tenant | `tenant_id` columns; org/team auth primitives; billing routes |
  | Marketplace | two-sided signup; payment splitting (Stripe Connect/Adyen); actor ratings |
  | CLI tool | `bin` field; `commander`/`yargs`/`oclif`/`clipanion`; no UI |
  | API-only service | server (Express/Fastify/Hono/NestJS/FastAPI) with no view layer |

  Plus cross-cutting end-user checks (any product with users): versioning/update strategy, crash &
  error reporting, telemetry/analytics privacy, first-run/onboarding, backwards-compatibility. If a
  detected type has no sub-playbook, note it and recommend a manual platform-idiom review — do **not**
  invent guidance.

That is the full set: **02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
21, 22**, plus foundation **01 / 01.5** and synthesis **00.1–00.4** — the 27.

### Anti-rot: live-discover fast-moving facts

Several dimensions hinge on facts that go stale (current OWASP Top 10, WCAG version + enforcement
state, runtime EOL dates, latest framework/library versions, current LLM model lineup + pricing,
store policies, Core Web Vitals thresholds, Baseline-supported platform features, current CVE state).
For those, **fetch the current authoritative source at audit-time** (WebFetch/WebSearch known
authorities; `npm view`/`npm outdated --json`/`pip index versions`/`gh api` for package state;
context7 for library docs) and **cite the source URL + fetch date + discovered value**, then compare
the codebase against it. If discovery is unavailable (no network, source moved), **note the gap
explicitly**, fall back to embedded knowledge with a `may be stale, last-known: <date>` caveat, and
**never fabricate** a currency claim. Dimensions that rely on discovery: 02, 03, 04, 08, 10, 13, 17,
18, 19, 20, 21. If discovery fell back across many dimensions, set stage `status` to
`done_with_concerns` and say so in `notes` so the orchestrator knows the findings are higher-risk for
staleness.

---

## Resolving DESIGN §12: CORE-always vs CONDITIONAL-by-fit (the scaling rule)

`DESIGN.md` §12 leaves open whether stage 7 runs the full 27-dimension sweep or a cost-scaled subset
for small MVPs. **Resolution:** run a **size-and-type-scaled subset** — a fixed CORE set on *every*
project, plus CONDITIONAL dimensions gated by product type and size. A tiny CLI MVP is never
subjected to a11y/SEO/i18n/sector-compliance; a real multi-surface product gets the breadth it needs.

This mirrors the source skill's own design (it already marks 04, 11, 18, 19, 20, 21, 22 as
"conditional" and runs partial selections like `/audit ship`); one-shot makes the gating
**deterministic** instead of a human typing a partial-audit invocation.

### CORE — always run (every project, no exceptions)

These four are the irreducible "is this safe and sound" floor. They apply to a CLI, a library, an API,
a web app, a mobile app — anything:

1. **02 — Security**
2. **08 — Dependencies & Supply Chain**
3. **06 — Testing & Quality**
4. **05 — Architecture Integrity** (correctness/structure)

Foundation **01 / 01.5** always run too (they are inputs the CORE set needs), and synthesis
**00.2 (findings) + 00.3 (remediation tickets)** always run to assemble the deliverables. Treat CORE +
foundation + synthesis as the non-negotiable baseline.

### CONDITIONAL — run only when the trigger fires

Each conditional dimension runs **iff** its trigger is present. Determine triggers from the **PRD
surfaces** (stage 1), the **stack** (stage 2 `STACK.md` / ADRs), and a quick repo scan — not from
guesswork:

| Dimension | Runs when … |
|---|---|
| **04 Accessibility** | there is a **web or mobile UI** surface |
| **10 Speed (perceived)** | there is a **web or mobile UI** surface |
| **15 UX** | there is a **UI** surface |
| **17 Frontend Modernization** | there is a **web** UI (frontend framework present) |
| **21 SEO** | there is a **public-facing web** UI (not an internal tool / API / CLI) |
| **20 i18n & l10n** | UI **and** the PRD implies more than one locale/market (else note "single-locale MVP — skipped") |
| **22 Sector Compliance** | the PRD/data model implies **regulated data** (health/PHI, cardholder data, children's data, student records, financial, government, EU-AI-Act risk tier) — pick the *specific* framework(s), don't run all 14 |
| **11 Serverless cold-start** | the stack is **serverless/edge** with a **connection-limited DB** |
| **18 AI / ML** | the stack has an **LLM/ML SDK** (anthropic, openai, vertex, bedrock, transformers, …) |
| **19 Product-Type** | a non-generic-web **product type is detected** (run the matching sub-playbook(s)) |
| **03 Privacy** | the app **collects/stores personal data** (almost always true for anything with user accounts; skip only for a pure stateless tool/library with no PII) |
| **12 DevOps**, **13 Cost** | there is **deployable infrastructure** (skip for a pure library published to a registry — note it) |
| **07 Documentation**, **14 Engineering Practice**, **16 Product Gaps** | run for any **product** intended to ship; for a throwaway internal script, lightweight-or-skip and say so |

### The decision is recorded, not silent

Whatever subset runs, **list the dimensions you ran and the dimensions you skipped with the reason**
(e.g. "21 SEO — skipped: internal API, no public web surface") in the findings report and reflect the
count in the stage-result `notes`. Skipping a dimension is a *recorded decision*, never a silent
omission — a reader must be able to see that a11y wasn't skipped by accident but because the project is
a CLI. When in doubt about a trigger, **run the dimension** (false-negative skips are worse than a few
extra cheap checks), but a clearly-inapplicable dimension (SEO on a CLI) should be skipped and noted.

### Worked examples

- **Tiny CLI MVP** (no UI, no PII, no LLM, published to npm): runs **02, 08, 06, 05** (CORE) + **19**
  (cli-tool sub-playbook) + **07/14/16** lightweight. Skips 03, 04, 10, 11, 12, 13, 15, 17, 18, 20,
  21, 22 — each noted. ~6–7 dimensions.
- **Public B2C SaaS web app, multi-locale, Stripe + Postgres on serverless**: runs CORE + **03, 04,
  10, 11, 12, 13, 14, 15, 16, 17, 19 (saas-multi-tenant + marketplace if two-sided), 20, 21, 22 (PCI
  via Stripe boundary)**. Possibly **18** if it has an AI feature. ~18–20 dimensions — the "real
  product" end of the scale.

---

## Findings report (synthesis)

Per-dimension audits may be written as separate docs under `docs/audits/` (e.g.
`security-audit.md`, `dependencies-audit.md`), but the **synthesis deliverable** stage 8 and the human
both read is **`docs/audits/findings.md`**. If it already exists from a prior run, append a new dated
section (and compute a delta: Closed / Mitigated / Persistent / Worsened / New) rather than
overwriting.

> **`docs/audits/findings.md` and the remediation tickets are REQUIRED pipeline artifacts** per
> `00-orchestration.md` §9 — the deliverable always lands. If this audit subagent's runtime prevents
> it from writing report `.md` files (e.g. a sandbox/runtime guard that blocks writing audit/findings
> files), it does **not** drop the deliverable: it returns the **structured findings** in its result
> and **the orchestrator writes them** to `docs/audits/findings.md` (and the remediation tickets into
> `docs/TICKETS.md`). Either way the artifact is produced — a runtime write-guard never reduces the
> deliverable from "the findings report exists" to "the findings were merely described."

Required elements (distilled from source Module 00.2):

- **Non-Negotiable Invariants** at the top — the rules the app must never violate; a finding that
  *violates an invariant is automatically Critical* regardless of likelihood. Baseline set: auth ≠
  authorization; never trust client-supplied tenant/user IDs; tenant-scoped queries enforce isolation
  server-side; no production secret in source/logs/bundles/AI-prompts; no admin route protected only
  by hidden UI; no destructive op without authz + logging + recovery; prod and dev never share
  credentials; every audit-eligible action (admin/billing/privilege/data-destruction) logged with
  actor+timestamp+target+outcome. Add domain invariants when 22 applies (e.g. "no card data persisted
  in app DB", "PHI never crosses the BAA boundary").
- **Overall Risk Level** rollup — one of LOW / MODERATE / HIGH / CRITICAL with a one-paragraph reason.
  CRITICAL = ≥1 unmitigated Critical or an invariant violated in prod; HIGH = multiple Highs or one
  Critical mid-mitigation; MODERATE = pattern of Mediums, posture sound; LOW = only Lows / hardening.
- **Risks by Severity** table (Critical / High / Medium / Low), each row: Risk · Likelihood (Likely /
  Possible / Unlikely, calibrated to exposure) · Impact · Source (which audit doc + section) ·
  Mitigation summary · Status. **Every row cites a source** — a finding without a source is rejected.
- **Dimensions run / skipped** list (the scaling-rule record above).
- **Out of Scope / Inconclusive** — anything needing real-device testing, production traffic, or
  network access that wasn't available. Inconclusive is a real answer; never fabricate.

Severity calibration (consistent across dimensions): **Critical** = data loss, RCE, exploitable PII
leak, broken auth, legal exposure, invariant violation; **High** = privilege escalation, persistent
UX failure, scaling cliff near current load; **Medium** = real issue, no immediate exploit/break;
**Low** = polish / best-practice deviation / future-proofing.

---

## Remediation tickets (the stage-8 hand-off) — format matches `05-tickets.md` exactly

Every finding worth fixing becomes **one atomic remediation ticket** appended to **`docs/TICKETS.md`**,
in the **identical `T-NNN` flat-file schema** that stage 5 derives and that stage 6 / stage 8 consume.
This is the load-bearing interface: stage 8 is just the coding engine pointed at these tickets, so they
must parse and behave exactly like stage-5 tickets. **One ticket = one coherent fix** (don't bundle
"fix all auth issues"; do bundle multi-file edits that serve one fix). The orchestrator owns `T-NNN`
numbering — allocate the next free ids in order, continuing the same sequence as the implementation
backlog.

Use the canonical one-shot ticket body (from `05-tickets.md` Part A), with the audit-specific fields
folded into Description and a security-specific **Verification Test** carried over from the source's
remediation-plan format:

```markdown
### T-NNN — <short imperative fix title>            <!-- e.g. "Hash passwords with argon2id in lib/auth/hash.ts" -->
- **Status:** open
- **Area:** <component / module the fix lives in>
- **Depends on:** <T-XXX  |  none>
- **Source contract:** docs/audits/<dimension>-audit.md#<section>   <!-- the audit finding, in the Source-contract slot -->
- **Description:** <evidence-cited description of the finding and the fix>
  - **Severity:** <Critical | High | Medium | Low>
  - **Dimension:** <Module NN — Name>
  - **Evidence:** <path/to/file.ext:LL>  (cite file + line; for absence findings, what was searched & where)

  **Acceptance criteria:**
  - [ ] <testable criterion 1 — the fix is in place>
  - [ ] <testable criterion 2>
  - [ ] <regression-safety: a new/updated test or a concrete manual check>

  **Testing:** <how each criterion is verified — command, route, fixture>

  **Verification Test:** <REQUIRED for security/privacy/sector findings — one concrete check that
  proves the *threat* is closed, not just that the criteria pass. e.g. "POST /api/export with an
  org_id from a different tenant returns 403 (not 200), via test/security/cross-tenant.spec.ts">
```

Field rules (same as `05-tickets.md`, with audit specializations):

- **Source contract** slot holds the **audit finding pointer** (`docs/audits/<dimension>-audit.md#<section>`
  + the file:line evidence in Description). The pre-code fidelity check in `05-tickets.md` C3 wants a
  real contract cite; for remediation tickets the analogue is a real audit-finding cite — a ticket
  that says "fix the auth issue" with no audit/code pointer is malformed and must be rejected before
  it is written. Optionally also cite the architecture clause the fix must keep honoring.
- **Acceptance criteria** — checkbox list, each criterion *testable and specific*; vague ACs are a
  fidelity failure the same as in stage 5.
- **Severity / Dimension / Evidence** live as sub-bullets of Description (the flat-file schema has no
  dedicated severity field; this keeps the body parseable while carrying the audit metadata stage 8
  prioritizes by).
- **Verification Test** is **required** for security, privacy, and sector-compliance findings (proves
  the threat is gone, distinct from Testing which proves the criteria) and recommended elsewhere.
- **Dependencies** — order so a prerequisite fix precedes its dependents; reference only `T-NNN`s that
  exist; no cycles.
- **Status** starts `open`. Closed remediation tickets follow the same lifecycle as stage-5 tickets
  (logbook entry + commit SHA on close), driven by stage 8.
- A human-only fix (rotate a real secret, change prod access controls, buy infra) carries an inline
  `[[BLOCKED B-NNN]]` in Description and is proposed as a blocked decision — stage 8 will not attempt
  it; it goes to the DECISIONS.md blocked queue.

Sequence the filed tickets dependency-first, then within independents by severity (Critical → High →
Medium → Low), so the stage-8 wave loop picks up the most severe unblocked work first. Optionally write
a brief `docs/audits/remediation-plan.md` index listing the filed tickets grouped by dimension with the
recommended sequence (mirrors source Module 00.3) — but the tickets in `docs/TICKETS.md` are the
authoritative artifact stage 8 consumes.

---

## Gate semantics (this stage emits; stage 8 enforces)

- **Stage 7 has no pass/fail gate.** It emits the findings report + remediation tickets and returns
  with `gate.ran: false`. "Clean" for the run as a whole is defined as **zero critical and zero high**
  findings — but that verdict is *reached at stage 8*, not asserted here. If stage 7 happens to find
  zero critical/high, it still files whatever medium/low tickets exist and returns normally; the
  orchestrator will see an empty critical/high set at the stage-8 re-audit and converge immediately.
- **Stage 8 (remediate) is the gate.** Per `00-orchestration.md` §6–§7, the orchestrator feeds the
  remediation tickets to the coding engine (`06-coding-run.md`), then **re-runs this same audit**.
  Loop: remediate → re-audit → remediate … until the re-audit shows **zero critical/high**, or
  `budget.max_remediation_cycles` (default 3) is exhausted. Any critical/high still open after the
  budget becomes a **RISK** (`R-NNN`, logged to `DECISIONS.md#risks`) rather than looping forever —
  consistent with the pipeline's proceed-with-flag policy. Medium/low findings that remain are also
  logged as accepted risks / carried tickets, not blockers.
- **Re-audit scope on subsequent cycles.** The first stage-7 run audits the full applicable subset.
  Each re-audit after a remediation cycle re-runs at minimum the dimensions that had open
  critical/high findings (to confirm closure) plus a CORE re-check (security/deps), since a fix can
  regress a neighbour. Cite closure evidence (the commit SHA / file:line that resolves each finding)
  when downgrading a finding's status across cycles.

The division of labour, restated: **stage 7 finds and tickets; stage 8 fixes and gates.** The auditor
never edits code, never blocks the run, and never asserts the run is "done" — it hands a precise,
evidence-cited, stage-5-format backlog to the remediation loop and lets the gate there decide.
