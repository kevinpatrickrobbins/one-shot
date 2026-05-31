# Architecture Contracts + Operational Substrate (Stage 3)

> Distilled from: the kickstart skill (SKILL.md + references/). Re-sync when: kickstart changes.

This is the procedure the `contracts` stage subagent follows. It drafts the architecture contracts a
project needs **beyond** what stages 1–2 already produced, plus the operational substrate
(`AGENTS.md`, `CLAUDE.md`, `docs/TICKETS.md`, `docs/LOGBOOK.md`). The output is a fleshed-out
`docs/architecture/` tree that a future session — human or agent — can read to know what the product
is, how it's built, and what's been decided, without reconstructing intent from code.

This stage runs **fully autonomous**: no human is present. kickstart's normal flow has an interactive
question loop and a "propose the contract list, wait for approval" checkpoint; **both are removed
here**. Use kickstart's own `--autonomous` path — skip the questions, make the best-guess scoping
decision yourself, and write every assumption into each contract's **Open questions** section. Defer
the rest through the ledger (`08-decisions-ledger.md`): reversible scoping choices become
`[[DECISION D-NNN]]`; anything credential/money/irreversible becomes `[[BLOCKED B-NNN]]`.

The **gate** for this stage is not here — it lives in `references/04-contracts-audit.md` (contracts
audit + a security-design review; threshold = **zero high-severity findings**). This file is the
*producer*; produce the contracts, file review tickets, return the result, and let the orchestrator
run the gate.

---

## 0. Inputs and the HARD pre-owned-set rule

By the time this stage runs, **stages 1 and 2 have already written, and gated, a fixed set of
artifacts.** They are **inputs**, not outputs of this stage:

| Pre-owned artifact | Owner stage | This stage's relationship |
|---|---|---|
| `docs/architecture/01-product/definition.md` | 1 (PRD) | read it; everything downstream references it |
| `docs/architecture/01-product/roadmap.md` | 1 (PRD) | read it; cross-link to it from the contract set |
| `docs/architecture/01-product/market-analysis.md` (if present) | 1 (PRD) | read it; it grounds product framing |
| `docs/STACK.md` | 2 (stack & infra) | read it; the locked stack is an input to most system contracts |
| `docs/architecture/adr/*` | 2 (stack & infra) | read them; they are *why* the stack is what it is |

**THE RULE (critical, non-negotiable):** these files are **fixed inputs**. This stage **references
them and builds on them, but NEVER re-drafts them, NEVER edits them, and NEVER flags them as gaps.**

- Do **not** write `01-product/definition.md`, `01-product/roadmap.md`, or `market-analysis.md`. They
  exist. Read them; cross-link to them.
- Do **not** write or touch `docs/STACK.md` or any file under `docs/architecture/adr/`. They exist.
  Read them; cite the ADRs from the system contracts.
- Do **not** produce a "gap report" that lists any pre-owned file as missing/stub/incomplete. If one
  looks thin, that is **not** this stage's concern — note it as a one-line observation in the returned
  `notes` and move on. Never re-open a gated artifact.
- This is a **clean line of ownership**, not a "detect and draft around" heuristic. There is no
  ambiguity to resolve: the five rows above are off-limits; everything else on the menu (§3) is fair
  game.

This stage drafts **only the REMAINING contracts**: `02-system/*`, `03-data/*`, design-system,
surface-area (admin / public-site / features / modules / integrations), compliance, performance, and
operations — whichever the project warrants — plus the operational substrate (§5).

> **Why the rule exists.** stages 1–2 each combine the strongest of two skills and pass their own
> quality gates; re-drafting their output would (a) destroy gated work, (b) risk drift between
> `definition.md` and the contracts that cite it, and (c) waste the run's budget. kickstart in
> isolation owns `01-product/*` and the first ADR; inside one-shot those are someone else's job,
> already done.

---

## 1. Mode: always brownfield-of-its-own-tree

kickstart distinguishes Mode A (greenfield, draft from scratch) from Mode B (audit an existing tree,
fill gaps). Inside one-shot the situation is **neither and both**: the repo already has a partial
`docs/architecture/` tree (the pre-owned set) but the rest is empty. Operate as a **scoped Mode A**:

- Treat `01-product/*`, `STACK.md`, `adr/*` as ground truth (the way Mode B treats existing contracts
  — read, never rewrite).
- Draft the remaining contracts from scratch (the way Mode A drafts), pulling facts from the PRD,
  STACK, and ADRs rather than asking a human.

There is no human to interview and no list to get approved, so kickstart's Step 1 (interview) and
Step 2 (propose-and-wait) collapse into a single autonomous act: **read the inputs, decide the
contract set yourself (§3), and start drafting.**

---

## 2. Procedure (autonomous, no-stop)

```
1. READ the pre-owned set (§0): definition.md, roadmap.md, market-analysis.md (if any),
   STACK.md, every adr/*. This is the entire factual basis. Do not ask; do not invent.
2. DERIVE the project's shape from those inputs (answers come from the docs, not a human):
     - product + primary user + core action          → from definition.md
     - single- vs multi-tenant                        → from definition.md / system intent
     - surfaces: public web / admin / API / native / CLI / extension / mobile / desktop
     - locked stack + hosting model                   → from STACK.md + adr/*
     - regulatory scope (HIPAA/PCI/GDPR/COPPA/…)       → from definition.md + data handled
3. SCOPE the contract set from the menu (§3). Include/exclude each dimension consciously.
     - Reversible scoping judgement calls → record as [[DECISION D-NNN]] (§7), keep going.
     - Anything needing a credential/account/spend to even specify → [[BLOCKED B-NNN]], keep going.
4. BOOTSTRAP the operational substrate (§5) FIRST, so contracts can reference it.
5. DRAFT the contracts in dependency order (§4) using the template (§6).
     - Unknown fact → `**OPEN:** {question}` inline; NEVER fabricate.
     - Every contract: Status header → review ticket → numbered sections → Files → Open questions.
6. FILE one review ticket per contract in docs/TICKETS.md (§5.3) and reference it from the header.
7. WRITE the kickoff LOGBOOK entry (§5.4).
8. RETURN the stage-result JSON (§8). The orchestrator then runs the gate (04-contracts-audit.md).
```

**No pacing checkpoints.** kickstart's "draft 2–4 then pause for the user" rhythm is a human-review
affordance; with no human, drafting runs straight through. The *gate* (04-contracts-audit) is the
review, performed by another subagent after this one returns. Drafting quality discipline still
applies — open questions stay open, facts stay sourced — but there is no mid-stage stop.

---

## 3. Contract-dimensions menu (which contracts for which project)

The full catalogue, grouped by tier, with **when to include / skip** for each. **Pre-owned rows are
struck through — never draft these here** (§0). Walk the whole menu and consciously include or
exclude each remaining row; the absence of a deliberate decision is itself a bug.

### Folder convention

```
docs/architecture/
├── 01-product/              ← PRE-OWNED (stage 1) — definition, roadmap, market-analysis
├── 02-system/               ← cross-cutting infrastructure contracts        (this stage)
├── 03-data/                 ← data model, schemas, asset pipeline           (this stage)
├── 04-design-system/        ← tokens, themes, grid (skip if no UI)          (this stage)
├── 05-components/           ← UI component contracts (custom lib only)      (this stage)
├── 06-primitives/           ← lower-level UI building blocks (if 05 exists) (this stage)
├── 07-blueprints-and-presets/ ← preset content (CMS / template products)   (this stage)
├── 08-admin/                ← admin / internal UI contracts                 (this stage)
├── 09-public-site/          ← public-facing UI contracts                    (this stage)
├── 10-features/             ← complex feature-domain contracts (Tier 2)     (this stage)
├── 11-modules/              ← plug-in module system                         (this stage)
├── 12-integrations/         ← third-party service integrations             (this stage)
├── compliance/              ← privacy, sector-specific, regulatory          (this stage)
├── performance/             ← scalability, speed, cost-at-scale             (this stage)
├── operations/              ← DevOps, deployment, on-call                   (this stage)
└── adr/                     ← PRE-OWNED (stage 2) — Architecture Decision Records
```

Number prefixes are ordering only. For a small project, collapse to a few folders (`02-system/`,
`03-data/`, plus whatever applies). Match whatever folder layout the pre-owned `01-product/` and
`adr/` already imply.

### Tier 1 — Always include

These exist for almost every software project. The pre-owned product/ADR rows are struck through.

- ~~`01-product/definition.md`~~ — **PRE-OWNED (stage 1). Do not draft.**
- ~~`01-product/roadmap.md`~~ — **PRE-OWNED (stage 1). Do not draft.**
- **`02-system/system-architecture.md`** — *always.* Top-level wiring: services/workers/databases,
  how they talk, what hosts what, the trusted/untrusted boundary. The "draw the boxes" doc (ASCII or
  mermaid diagram). **Anchors on STACK.md + the ADRs** — cite them, don't re-justify the stack.
  **Specify vendor-neutral interfaces for replaceable vendors.** Stage 2 recommends abstraction layers
  (ports/adapters) for vendors that aren't lock-in; the contract carries that through. Where STACK.md
  picks a replaceable vendor, the system-architecture contract (and any relevant `12-integrations/`
  contract) defines the **vendor-neutral port** — `PaymentProvider`, `Mailer`, `AuthProvider`,
  `BlobStore`, etc. — and names the stage-2 vendor only as the **configured adapter behind it**, never
  hardwired throughout the design. This keeps a vendor swap a config/adapter change rather than a
  rewrite, and keeps the contracts consistent with the STACK.md vendor decisions. (Don't re-run stage
  2's vendor comparison — just specify the port and reference the chosen adapter.)
- **`02-system/security.md`** — *always.* Threat model + mitigations specific to *this* product
  (account takeover, cross-user data leakage, supply-chain, etc.) and how the *chosen stack* mitigates
  each. Not "we use HTTPS" boilerplate. This is the contract the **security-design review** half of
  the gate scrutinizes — make the threat model real. **If the project has no secrets and no
  vendors** (e.g. a pure CLI/library), the security contract states the absence of a `.env.example`
  as a **deliberate negative rule** ("No secrets or vendor keys exist, so there is no `.env.example`")
  — consistent with `STACK.md` §6 (`02-stack-infra.md`) — and the audit must **not** flag the missing
  file.
- **`02-system/observability.md`** — *always.* Structured-logging schema, metric naming, tracing,
  error reporting, alerting policy + runbook pointers.
- **`03-data/data-model.md`** — *almost always* (skip only if zero persistent state). ID format
  (ULID/UUID), timestamps, soft-delete, tenant-scoping at the row level, JSON/JSONB conventions,
  reserved columns, migration policy pointer.
- ~~`adr/0001-*` (and onward)~~ — **PRE-OWNED (stage 2). Do not draft.** Reference them from the
  system contracts (`see [adr/0003-database.md](../adr/0003-database.md)`).

### Tier 2 — Conditional (include when applicable)

| Contract | Include when | Skip when |
|---|---|---|
| `02-system/multi-tenancy.md` | >1 customer/org in shared infra | single-tenant |
| `02-system/authentication.md` | any user accounts (even admin-only) | purely public, no logins |
| `02-system/permissions-and-rbac.md` | multiple roles | single role |
| `02-system/api-design-conventions.md` | exposes an API (HTTP/GraphQL/RPC), internal or external | no API surface |
| `02-system/billing-and-subscriptions.md` | charges money | free / internal |
| `02-system/tenant-lifecycle.md` | multi-tenant AND tenants provisioned/suspended/deleted via flows | single-tenant / static |
| `02-system/custom-domains.md` | tenants attach their own domains (BYO-domain) | subdomains only / not web |
| `02-system/rate-limiting.md` | public API surface or any abuse-degradable path | internal-only, trusted callers |
| `02-system/cache-strategy.md` | caches HTTP responses / computed views / lookups | stateless fast-primary reads |
| `02-system/background-jobs.md` | async work (email, image proc, batch, webhook fan-out) | pure request/response |
| `02-system/migration-system.md` | relational DB | schemaless / no DB |
| `03-data/asset-pipeline.md` | users upload files | no uploads |
| `03-data/content-modeling.md` | manages structured content (CMS, collections) | purely operational data |
| `04-design-system/design-tokens.md` | has UI and design consistency matters | CLI / API-only |
| `04-design-system/themes.md` | multiple themes (per-tenant/per-user) | single fixed theme |
| `05-components/` + `06-primitives/` | team owns a custom component lib with non-obvious behavior | off-the-shelf lib (shadcn/Radix/MUI) or UI not yet stable |
| `07-blueprints-and-presets/` | ships pre-built structured content users start from (CMS templates) | no user-facing templates (most non-CMS SaaS) |
| `08-admin/` | dedicated admin/internal UI distinct from main surface | admin inline with main product |
| `09-public-site/seo-metadata.md` | public-facing website | all surface behind login |
| `09-public-site/accessibility.md` | any public UI exists | internal-only |
| `09-public-site/static-renderer.md` / `dynamic-renderer.md` | interesting rendering (SSG/ISR/streaming SSR) | standard SSR or pure CSR |
| `09-public-site/forms.md` | public forms (contact/newsletter/lead-gen) | no public forms |
| `09-public-site/navigation.md` | non-trivial nav (mega-menus, configurable, multi-level) | flat/static nav |
| `10-features/<feature>.md` | feature with multi-step workflow / non-obvious state machine / role-specific behavior | straightforward CRUD (covered by data-model) |
| `11-modules/` | plug-in/module system, features added/removed per tenant | monolithic feature set |
| `12-integrations/<service>.md` | integrates a named 3rd-party (Stripe, Resend, Sentry, MCP, …) | no integrations beyond infra (those are ADRs) |

**Feature contracts (`10-features/`)** — one file per major feature domain, covering: state machine /
flow (every state, transition, terminal state); triggering conditions; actors (who initiates /
approves / is notified); side effects (DB writes, emails, notifications per transition); edge cases
(skipped / repeated / reversed / timed-out steps); open questions. Cover the whole flow, not
individual endpoints — those live in the API contract.

### Tier 3 — Compliance (include based on regulatory scope, derived from the PRD)

| Contract | Include when |
|---|---|
| `compliance/privacy.md` | collects any user data beyond pure telemetry (i.e. nearly always) |
| `compliance/gdpr.md` / `ccpa.md` / `quebec-law-25.md` | serves users in that jurisdiction |
| `compliance/hipaa.md` | processes Protected Health Information |
| `compliance/pci-dss.md` | handles card data directly (NOT via Stripe Elements, which keeps PAN out of scope) |
| `compliance/soc2.md` | sold to enterprises that ask for SOC 2 |
| `compliance/coppa.md` | knowingly collects data from under-13 users |
| `compliance/eu-ai-act.md` | uses AI in a regulated category (limited-risk transparency / high-risk) |
| `compliance/casl.md` | sends commercial messages to Canadian recipients |
| `compliance/ferpa.md` · `glba.md` · `fedramp.md` · `iso27001.md` · `nis2.md` · `dora.md` · `canadian-provincial-health.md` | the framework applies (specialized; most skip) |

Most projects need at least `privacy.md`. Sector-specific ones come in only when the product touches
regulated data — and the PRD is where that scope is established, so derive it from there, never guess.

### Tier 4 — Performance

| Contract | Include when | Skip when |
|---|---|---|
| `performance/scalability.md` | traffic could stress a default deploy | internal tool, small traffic |
| `performance/speed.md` | perceived performance is a differentiator | UX forgiving of slowness |
| `performance/cost-at-scale.md` | pay-per-use infra (Workers/Lambda/Neon) | flat-cost hosting |
| `performance/serverless-coldstart.md` | serverless AND bursty/sparse traffic | always-on / steady |

Note: STACK.md / ADRs already record cost cliffs from stage 2 — `cost-at-scale.md` *references* that,
it doesn't redo it.

### Tier 5 — Operations

| Contract | Include when | Skip when |
|---|---|---|
| `operations/devops.md` | non-trivial deploy pipeline exists | "push to main, it ships", no CI to document |
| `operations/cost.md` | wants explicit cost tracking/budgets | cost not watched yet |
| `operations/engineering-practice.md` | a team with multiple contributors needs shared PR/review/branch conventions | **solo project — put workflow rules in AGENTS.md instead, do NOT write this contract** |

### Tier 6 — Product-type-specific

When the project matches a type, pull its extra contracts:

- **SaaS, multi-tenant** — `multi-tenancy.md`, `tenant-lifecycle.md`, `billing-and-subscriptions.md`,
  `custom-domains.md` (Tier 2).
- **API-only** — emphasize `api-design-conventions.md`, `rate-limiting.md`, `observability.md`; skip
  UI contracts.
- **CLI tool** — emphasize a clear command-UX section (the *definition* is pre-owned) and
  `operations/devops.md` (distribution: brew/npm/PyPI/binary); skip most system contracts.
- **Browser extension** — `02-system/extension-permissions.md` (MV3 / WebExtensions manifest, host
  perms, content-script boundaries) + `02-system/extension-store-policies.md`.
- **Electron** — `02-system/electron-process-model.md` (main/renderer, IPC) +
  `electron-updates.md` + `native-integrations.md`.
- **React Native / Expo / native mobile** — `native-build-pipeline.md` + `app-store-policies.md` +
  `push-notifications.md`.
- **Marketplace** — `supply-side.md` + `demand-side.md` + `trust-and-safety.md` + `payouts.md`.
- **PWA** — `service-worker.md` + `install-prompt.md` + `offline-strategy.md`.
- **AI / ML system** — `model-selection.md` + `prompt-versioning.md` + `eval-strategy.md` +
  `cost-and-latency-budget.md` + `compliance/ai-transparency.md`.

### Quality contracts — defer at kickoff

`quality/testing-strategy.md`, `quality/dependencies-and-supply-chain.md`,
`quality/documentation-and-onboarding.md` are usually over-engineering on day one. **Do not draft
them now** — instead surface them in the kickoff LOGBOOK / as deferred tickets (revisit triggers:
"after the first real test suite exists", "when the dep graph is non-trivial"). Exception: if the PRD
states an enterprise/regulated target, pull them forward to Tier 2.

### Decision framework (when unsure whether to include)

1. Will a future session be confused without this written down? → include.
2. Is the decision likely to change? → contract it (so change is deliberate).
3. Could it trip someone up if they didn't know it? → contract it.
4. Is it just "which library we picked"? → that's an ADR (pre-owned), not a contract — skip.
5. Would it be 80% boilerplate? → skip; write it when there's real content.

Bias **toward** inclusion for security / multi-tenancy / billing / compliance (high-stakes). Bias
**toward** exclusion for UI/design contracts that haven't crystallized. Since there's no human to
confirm scope, borderline inclusions/exclusions are logged as `[[DECISION D-NNN]]` so the human can
adjust post-run.

---

## 4. Drafting order (dependency-first)

Foundation before the layers that depend on it. (Steps that would touch pre-owned files are absent by
design.)

1. **Operational substrate** (§5) — so contracts can reference `AGENTS.md`, `CLAUDE.md`, `TICKETS.md`.
2. `02-system/system-architecture.md` — top-level wiring (cites the pre-owned ADRs + STACK.md).
3. Other `02-system/*` — multi-tenancy, security, auth, API conventions, observability, etc.
4. `03-data/*` — data model, asset pipeline, content modeling.
5. Surface-area — `04-design-system/`, `05/06` components, `08-admin/`, `09-public-site/`,
   `10-features/`, `11-modules/`, `12-integrations/`.
6. Compliance / performance / operations last — they reference everything above.

Drafting runs straight through (no checkpoints, §2). Early contracts ground later ones, so getting
`system-architecture.md` and `security.md` right first keeps the rest consistent.

---

## 5. The operational substrate

Create these **before** the architecture contracts so the contracts can reference them. one-shot
**ships templates for TICKETS.md and LOGBOOK.md** in `assets/templates/` — start from those so the
formats match what the orchestrator and later stages expect. `AGENTS.md` and `CLAUDE.md` have no
shipped template; build them from the patterns below. **Customize everything to the project** —
verbatim boilerplate is a failure; a substrate that reads like *this* project specifically is the bar.

> **What this stage does NOT create:** `README.md` (optional, leave to Finish or a deferred ticket if
> missing), `docs/STACK.md` (PRE-OWNED, stage 2). `DECISIONS.md` and `.one-shot/run-state.json`
> already exist (stage 0). This stage adds `AGENTS.md`, `CLAUDE.md`, `docs/TICKETS.md`, `docs/LOGBOOK.md`.

### 5.1 `AGENTS.md` (repo root)

Instructions for any AI coding agent in this repo. **Pointer-heavy** — content lives in
`docs/architecture/`; this file points at it. Essential sections:

- **§0 Working environment (read first).** one-shot runs unattended and produces a project with **no
  human team yet**, so default to the **solo-dev** posture: commits go to `main`, tickets live in
  `docs/TICKETS.md` (not GitHub Issues), no PR-gated review chains, "approval" ≠ "a reviewer signed
  off". This matters because it stops every downstream doc/audit from inventing PR/review workflows
  that don't exist. (If the PRD clearly implies a team product, note the team workflow instead — but
  absent that signal, solo-dev is the safe default and should be stated explicitly.)
- **§1 Role & scope** — what the agent does; and a **MUST NOT** list: don't invent requirements,
  don't add deps without approval, don't propose alternatives to the locked stack (`docs/STACK.md`),
  don't bypass validation (`eslint-disable`/`@ts-ignore`/relaxed configs), don't edit architecture
  contracts without surfacing the change first.
- **§2 Tech stack** — one line: "see `docs/STACK.md` (locked); do not propose alternatives."
- **§3 Architecture overview** — point at `02-system/system-architecture.md`; don't duplicate it.
- **§4 Critical concerns** — pull from the threat model: e.g. tenant isolation →
  `02-system/multi-tenancy.md` (any cross-tenant access is a critical bug); PHI →
  `compliance/hipaa.md`. One bullet per top concern, each a pointer.
- **§5 Repository structure** — the top-level tree, one line per folder.
- **§6 Coding standards** — language/style/testing expectations.
- **§7 Testing & safety** — never remove tests; add tests for new logic; name the critical test gates.
- **§8 Ticketing** — point at `docs/TICKETS.md`; "create a ticket to defer/track *future* work, not
  for what you're about to do this session."
- **§9 Documentation expectations** — update affected contracts when behavior changes; surface a
  code-vs-contract contradiction before making it.

### 5.2 `CLAUDE.md` (repo root)

Thin Claude-specific quick-reference; loaded into context independently of AGENTS.md.

- Open with the one-line pitch + pointers to the **pre-owned** `01-product/definition.md` and
  `roadmap.md` as the product source of truth.
- If solo-dev, repeat the §0 solo-dev banner (CLAUDE.md is loaded separately, so it must restate it).
- Import the heavy files: `@AGENTS.md` and `@docs/architecture/02-system/system-architecture.md`.
- **Architecture at a glance** — 2–3 sentences, then point at `system-architecture.md`.
- **Common commands** — dev / build / typecheck / lint / test / DB-migration commands (read them from
  STACK.md + package manifest; if not yet known, `**OPEN:**` them — don't fabricate scripts).
- **Repo-specific gotchas** and **Workflow rules** (e.g. "commit a ticket the same turn it passes
  typecheck + tests").

### 5.3 `docs/TICKETS.md` — from `assets/templates/TICKETS.md`

Start from the shipped template. Its ticket body format is:

```
### T-NNN — <short imperative title>
- **Status:** open
- **Area:** <component / module>
- **Depends on:** <T-XXX, …  or  none>
- **Source contract:** <docs/architecture/...  the contract this implements>
- **Description:** <what to build, acceptance criteria>
```

Status lifecycle: `open` → `in-progress` → `closed` (or `blocked` while waiting on a dependency).
IDs are `T-NNN`, zero-padded, sequential, monotonic.

**This stage's job in TICKETS.md is the review tickets only** — one per contract drafted:

```
### T-NNN — Review and ratify <contract path>
- **Status:** open
- **Area:** docs / architecture
- **Depends on:** none
- **Source contract:** docs/architecture/<...>
- **Description:** Review the drafted <name> contract; ratify (flip Status header to ✅) or revise.
```

Reference the matching `T-NNN` from each contract's Status header. (Stage 4 derives the
*implementation* tickets from these contracts later — this stage files **only** the ratification
review tickets.)

> **ID ownership:** allocate `T-NNN` sequentially within TICKETS.md. The orchestrator owns the
> `D-`/`B-`/`R-` ledger ids (§7–§8); the stage proposes decisions and the orchestrator numbers them.
> `T-` ticket ids are local to TICKETS.md and the stage manages them directly.

### 5.4 `docs/LOGBOOK.md` — from `assets/templates/LOGBOOK.md`

Start from the shipped template (kickoff entry seeded by stage 0). Append a contracts-stage entry,
newest at the bottom:

```
## <date> — Architecture contracts drafted (one-shot stage 3)

- Drafted: <list every contract file written>
- Review tickets opened: T-NNN … T-NNN (one per contract)
- Deferred scoping decisions: D-NNN … (see DECISIONS.md)
- Top cross-contract open questions: <3–5 of the biggest>
- Pre-owned inputs relied on (not modified): 01-product/*, STACK.md, adr/*
- Next: gate (contracts-audit + security-design review), then stage 4 (derive tickets).
```

One short entry; reference tickets/decisions by id so it survives file moves.

### 5.5 Review-ticket filing — one per contract

For **every** contract drafted, file its `T-NNN: Review and ratify <contract>` ticket (§5.3) and
back-reference it from the Status header. A contract with no review ticket stays "Draft — Unreviewed"
forever — that's the anti-pattern this prevents. Do **not** file review tickets for the pre-owned set
(their review belongs to stages 1–2).

---

## 6. Contract format (match exactly)

Every contract this stage writes uses the template shipped at
`one-shot/assets/templates/contract-template.md` — **the same template stage 1 used for the product
contracts**, so the entire `docs/architecture/` tree reads as one uniform set. The shape:

```markdown
# {Title — short, descriptive, title-case}

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-NNN](../../TICKETS.md)

{One- or two-paragraph intro: what this covers, what it does NOT cover, cross-refs to related
contracts. Reader knows within 10 seconds if they're in the right doc.}

---

## 1. Purpose & scope
### 1.1 In scope
- {specific — "tenant data isolation at the DB row level via RLS" beats "data isolation"}
### 1.2 Out of scope
- **{Related concern}** — see [other-contract.md §N](./other-contract.md)

---

## 2. {First substantive section — the core concept/model: state machine, data model, flow}
### 2.1 {sub-section}
```
{ASCII diagram / code block / state table — whichever fits}
```

---

## 3. {Second substantive section}
| Column A | Column B |   ← tables for enums, transitions, role-permission matrices
|---|---|

---

## N. Common mistakes (forbidden patterns)   ← optional but valuable when there are gotchas
| Pattern | Why it's wrong |
|---|---|

---

## N+1. Files
| File | Role |
|---|---|
| `path/to/handler.ts` | {one-liner} |   ← forward-looking for greenfield: the files that WILL exist

---

## N+2. Open questions
- **{Real question}** — {why open, what resolves it}. Defer until {trigger} / decide-by {date} / blocked-on {thing}.
```

### Style rules (non-negotiable for set consistency)

- **Imperative, present tense.** "The handler validates the hostname" — not "will validate" / "we
  validate."
- **No "we" / "the team" / "the reviewer"** as actors. "The system" is durable; in a solo-dev project
  there is no team. (This dovetails with the AGENTS.md solo-dev posture, §5.1.)
- **No marketing voice.** Internal contract, not a brochure.
- **Define jargon inline on first use:** "RLS (row-level security — Postgres per-tenant row isolation)
  …" then drop the parenthetical.
- **Numbered top-level + sub sections** (`## 3.`, `### 3.2`); stop at three levels deep.
- **Tables** for enums/transitions/matrices; **fenced code blocks** with language tags for
  schema/payloads/diagrams.
- **Cross-references as relative-path markdown links**, section-level where possible
  (`see [foo.md §3.2](./foo.md)`).
- **Status line always present**, pointing at the review ticket. Ratification later flips
  `⚠ Draft — Unreviewed` → `✅ Ratified`.

### Open-questions discipline (this is how no-stop autonomy stays honest)

- **Every contract has open questions.** An empty section means either the topic is genuinely complete
  (rare on a fresh draft) or — far more likely — something was made up. Always have ≥1 item.
- **Phrase each as a real question with a resolution trigger**, not a vague pointer. Bad: "future work
  on rate limiting." Good: "Per-tenant rate-limit default — currently 100 req/min free tier; should it
  scale with plan tier? Defer until first complaint or 1000 active tenants."
- **`**OPEN:** {question}` inline** wherever a section needs a fact you don't have. **Never fabricate
  a decision to fill a gap** — that is the single worst failure mode, because the gate and every
  downstream stage will trust the invented fact. An autonomous run with no human to catch fabrication
  must hold this line absolutely.

---

## 7. Autonomy: deferring instead of stopping

This stage never pauses for input. When it hits something a human would normally decide, classify it
(see `08-decisions-ledger.md`) and keep going:

- **Reversible scoping / spec judgement** (include this contract or not? assume single-region? pick a
  placeholder default value an MVP can run with?) → choose the sensible option, mark it inline with a
  greppable `[[DECISION D-NNN: <short> ]]` token, and record it. The stage *proposes* the decision in
  its result; the **orchestrator allocates the actual `D-NNN` id** and writes the `DECISIONS.md` row.
- **Credential / money / irreversible** (a contract can't be specified without provisioning a real
  account, a paid service, a domain, a secret) → **never attempt it.** Mark the spot
  `[[BLOCKED B-NNN]]`, propose the block in the result with exactly what the human must do; the
  orchestrator assigns the `B-NNN` id and queues it in `DECISIONS.md`. Specify *around* the block
  (e.g. reference a `.env.example` key, not a real secret).
- **A genuinely unknown fact** (not a decision — just missing) → `**OPEN:**` it inline; do not
  invent. Open questions are the honest record of what the draft doesn't yet know.

The contracts stage rarely needs `[[BLOCKED]]` — specifying a design doesn't usually require a
credential — but the path exists for the cases that do (e.g. "compliance contract can't be finalized
without the BAA the vendor hasn't signed"). The common cases are `[[DECISION]]` (scoping calls) and
`**OPEN:**` (unknowns). The IDs (`D-`/`B-`/`R-`) are owned by the orchestrator; this stage only
proposes and uses the inline tokens.

---

## 8. Stage-result contract (what this subagent returns)

At the end, return **exactly this JSON object and nothing else** (per `00-orchestration.md` §4). The
orchestrator reads it, reconciles `DECISIONS.md` ids, records artifacts, then dispatches the gate
(`04-contracts-audit.md`).

```json
{
  "stage": "contracts",
  "status": "done",
  "artifacts": [
    "AGENTS.md",
    "CLAUDE.md",
    "docs/TICKETS.md",
    "docs/LOGBOOK.md",
    "docs/architecture/02-system/system-architecture.md",
    "docs/architecture/02-system/security.md",
    "docs/architecture/02-system/observability.md",
    "docs/architecture/03-data/data-model.md",
    "..."
  ],
  "gate": { "ran": false },
  "decisions": [
    { "id": "D-NNN", "type": "deferred", "summary": "scoped out custom-domains.md — subdomains-only MVP", "placeholder": "subdomain routing assumed" }
  ],
  "notes": "Drafted N contracts + 4 substrate files; one review ticket each. Pre-owned 01-product/*, STACK.md, adr/* read and cross-linked, not modified."
}
```

- **`status`** — `done` when the contract set + substrate are drafted and review tickets filed.
  `done_with_concerns` if drafted but with a caveat the orchestrator should see (e.g. an unusually
  large open-questions surface). `needs_context` only if a pre-owned input is actually missing/empty
  and the stage truly cannot proceed (the orchestrator then supplies it / re-dispatches).
  `blocked` only on a fatal condition (a required pre-owned artifact absent — but that is really a
  stage-1/2 failure to surface).
- **`gate.ran` = false** — this stage does not self-gate; the contracts-audit + security-design review
  runs as a separate dispatch (`04-contracts-audit.md`), threshold **zero high-severity findings**.
- **`decisions`** — every `[[DECISION]]` / `[[BLOCKED]]` the stage made, with `id` as a *proposed*
  placeholder; the orchestrator assigns the real global id and writes `DECISIONS.md`.
- **`artifacts`** — every file written (substrate + contracts), repo-relative. Never list a pre-owned
  file here; this stage didn't produce it.

---

## 9. Anti-patterns (autonomous-run failure modes)

- ❌ **Re-drafting / editing / gap-flagging any pre-owned file** (`01-product/*`, `STACK.md`,
  `adr/*`). The single most important rule (§0). They are gated inputs; reference, never touch.
- ❌ **Filling a gap with plausible fiction.** No human will catch it; the gate and downstream stages
  will trust it. Use `**OPEN:**` instead. Always.
- ❌ **Generic boilerplate.** A `security.md` that fits any web app is worthless — the security-design
  gate will fail it. Specifics: threats *this* product faces → mitigations *this* stack offers.
- ❌ **A contract with no open questions.** Almost always means something was invented.
- ❌ **Forgetting a review ticket.** Each drafted contract needs its `T-NNN: Review and ratify …`
  ticket, referenced from its header.
- ❌ **Inventing a team workflow** (PRs, code-review chains, GitHub Issues) when the project is the
  unattended solo-dev default. Match the AGENTS.md §0 posture.
- ❌ **Pausing to ask for input or to "propose the list for approval".** There is no human; decide,
  log via the ledger, and keep drafting. The gate is the review.
- ❌ **Allocating `D-`/`B-`/`R-` ids locally.** Propose decisions in the result; the orchestrator
  numbers them. (Only `T-` ticket ids are the stage's to allocate.)
- ❌ **Drafting deferred quality contracts** (`testing-strategy`, `dependencies-and-supply-chain`,
  `documentation-and-onboarding`) at kickoff. Surface them as deferred items unless the PRD demands
  them.

---

## 10. Done criteria

The stage is done when the repo has:

1. **Operational substrate:** `AGENTS.md`, `CLAUDE.md`, `docs/TICKETS.md` (from template),
   `docs/LOGBOOK.md` (from template, with a contracts-stage entry).
2. **`docs/architecture/`** populated with the **remaining** agreed contract set (everything except
   the pre-owned `01-product/*` and `adr/*`), each drafted in the shared template, each with a Status
   header pointing at a review ticket.
3. **`docs/TICKETS.md`** carrying one `Review and ratify` ticket per drafted contract.
4. **`docs/LOGBOOK.md`** with the contracts-stage entry (drafted, tickets, open questions, deferrals).
5. **Every scoping decision logged** as `[[DECISION]]` (proposed in the result) and every unknown left
   as `**OPEN:**`; nothing fabricated.
6. **The pre-owned set untouched** and cross-linked from the new contracts.
7. **The stage-result JSON** returned (§8) so the orchestrator can run the gate.

A future session reading `docs/architecture/` should know what the product is (from the pre-owned
product contracts), how it's built (from these system/data/surface contracts), and what's still open
(from the open-questions sections and `DECISIONS.md`) — with no one in the room.
