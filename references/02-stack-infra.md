# Stage 2 — Stack, Infrastructure & Vendor Selection

> Distilled from: net-new to one-shot. Re-sync when: DESIGN.md §8 changes.

This is the procedure a **fresh subagent** follows to choose the technology stack, infrastructure,
and **third-party vendors** for a one-shot run, and to write it down as durable contracts. It is the
**only net-new component** in the pipeline — every other stage distils an existing skill; this one is
original logic.

**Vendor neutrality is the spine of this stage.** Infrastructure and every third-party vendor are
chosen **on merit, not by default**: Cloudflare is a strong candidate for the infra/compute/storage
layer where it fits, but it must *win* on cost/ease — and payments, auth, email/SMS, databases, blob
storage, search, and analytics each get a real comparison rather than a baked-in favorite. There is
no automatic Stripe-over-others, Neon-over-Supabase, WorkOS-over-Clerk, or Resend-over-Postmark
preference here. Lock-in is permitted when it is genuinely the best choice — but then it is a logged,
reasoned decision, not an accident.

It runs **fully autonomously — there is no human to consult.** Where a normal architect would ask
"do you already have an AWS account? what's the budget? do you care about vendor lock-in?", this
stage instead **reads the PRD, infers a defensible answer, and labels it** — deferring reversible
choices through the ledger and blocking anything that would need a credential, money, or an
irreversible action (see `08-decisions-ledger.md`).

**Sole-ownership rule (hard boundary).** This stage is the **sole owner** of `docs/STACK.md` and
`docs/architecture/adr/*`. Once written and gated, those files are **fixed inputs** for every later
stage. Stage 3 (`03-contracts.md`) reads them, cites the ADRs from its system contracts, and **never
re-drafts them or flags them as gaps.** Conversely, this stage **never touches** `docs/architecture/
01-product/*` — that is Stage 1's pre-owned territory (read it, infer from it, do not edit it).

Read `08-decisions-ledger.md` alongside this file — it defines how to defer (`[[DECISION D-NNN]]`)
vs. block (`[[BLOCKED B-NNN]]`).

---

## 1. Purpose & scope

### 1.1 In scope — this stage exclusively owns

| Artifact | What it is |
|----------|------------|
| `docs/STACK.md` | The locked stack: languages, frameworks, runtime/hosting, datastores, **the chosen third-party vendors per capability**, key dependencies (each with its license), the ~$0 MVP cost model, and the named cost cliffs. The single source of truth for "what is this built on, which vendors does it use, and what will it cost." |
| `docs/architecture/adr/0001-*.md` … | One **Architecture Decision Record** per *major* locked decision (runtime/hosting, primary datastore, framework, language for any non-default surface, **each third-party vendor chosen for a capability category**, each significant or license-sensitive dependency). Each vendor ADR records the 2–3-candidate comparison and the merit verdict as an overridable `[[DECISION]]`. ADRs are numbered from `0001`, zero-padded to 4 digits, in decision order. |

### 1.2 Out of scope

- **What the product *is*** — owned by Stage 1 (`docs/architecture/01-product/*`). Read it; never edit it.
- **System / data / design / security / observability contracts** — owned by Stage 3
  (`03-contracts.md`). Do **not** draft `02-system/system-architecture.md`, data models, etc. here.
  This stage picks the *stack*; Stage 3 wires it into contracts and cites your ADRs.
- **Cost-at-scale modelling beyond MVP** — Stage 3's `performance/cost-at-scale.md` *references* the
  cost cliffs you name here; do not pre-empt it. Your job is the **~$0 MVP** economics and the
  cliff *boundaries*, not a full growth-stage forecast.
- **Provisioning anything** — creating accounts, buying domains, generating API keys, running
  `wrangler login`, deploying. All of that is **blocked** (§7), never attempted.

---

## 2. Inputs and the autonomy contract

**Inputs (from run-state and the repo):**
- `concept` — the one-line concept.
- `docs/architecture/01-product/definition.md` — the PRD proper (problem, users, requirements,
  non-functional requirements, constraints). **This is your primary source.**
- `docs/architecture/01-product/roadmap.md` — phasing; tells you what's MVP (Phase 1) vs. later, so
  you size the stack for Phase 1 and only note where later phases force a different choice.
- `docs/architecture/01-product/market-analysis.md` (if present) — competitor stacks can hint at
  proven choices, but never copy a competitor's stack uncritically; fit-to-*this*-PRD wins.
- **Optional preferences / constraints (if the run was given any)** — a stakeholder may pass
  stack/vendor preferences via the concept, the PRD's constraints section, or an explicit
  preferences input. Honor them when present; **decide autonomously when absent — never block on
  their absence.** Recognized forms:
  - **Pinned vendors** ("use Stripe", "must run on AWS", "Supabase for the DB") → treat as a fixed
    input: adopt it, still record *why* it fits in its ADR, and skip the merit comparison for that
    one capability (note in the ADR that it was pinned, not competed).
  - **Region / data-residency** ("EU-only", "data stays in Canada") → a hard filter that can
    eliminate otherwise-cheaper vendors/regions; document the constraint on every affected choice.
  - **Open-source / self-hostable bias** → weight permissive-licensed and self-hostable options up
    in every comparison (still pick on overall merit; record the bias as the tie-breaker when used).
  - **Budget ceiling** → tightens which paid tiers are even on the table (default ~$0 MVP if silent).
  - **"Avoid X"** ("no Google", "not Vercel") → an exclusion filter; the named option is off the
    table and the ADR notes the exclusion.
  Where preferences are silent, **infer the most defensible value and tag it `(assumed)`** — exactly
  as for any other unstated driver (§3.1). Record honored preferences and inferred defaults alike in
  `STACK.md` §2.

**No user is available *to consult mid-run*.** The optional preferences above are the only stakeholder
signal, and they are read once up front, never solicited. Apply the autonomy contract every time an
architect would normally ask:

| Situation | What a human architect would do | What this stage does instead |
|-----------|--------------------------------|------------------------------|
| Need to know budget ceiling, existing cloud accounts, team language skills, lock-in tolerance, expected scale | Ask the stakeholder | **Infer from the PRD** (§3.1) and from any optional preferences (§2). Default budget = **~$0 MVP** unless stated otherwise. Record every inference as an assumption in `STACK.md` §2 and, where it's a genuine fork, as `[[DECISION D-NNN]]`. |
| Which infra/compute/storage platform, and which vendor for a capability (payments, auth, email, DB, search, …) | Ask "do you have an account / a preference?" | **Choose on merit**, not by default: honor any pinned preference (§2); otherwise run the comparison — Cloudflare for infra (§4), each vendor by criteria (§4.3) — and pick on **fit → lowest MVP-scale cost → easiest infra** (+ regional fit, license/lock-in). Cloudflare is a frequent winner for infra but **must win, not be assumed**. Record the comparison as an overridable `[[DECISION D-NNN]]` in an ADR. |
| A reversible choice between near-equivalent options (Hono vs. itty-router; Drizzle vs. Kysely; which permissive UI lib; which of two comparable vendors) | Ask for a preference | **Pick the better-fit default**, mark it `[[DECISION D-NNN: <short>]]` at the use site (in `STACK.md` and the relevant ADR), record it for the orchestrator's `decisions` list. |
| A credential / money / irreversible / outside-world action (create a CF/Neon/Vercel account, register a domain, generate a real API key, deploy, add a paid plan) | Do it / ask permission | **Never attempt it.** Mark `[[BLOCKED B-NNN]]`, record it as a `blocked` decision, and continue with a *placeholder* (e.g. a `.env.example` key name, a `wrangler.toml` with a `[[d1_databases]]` binding but no real `database_id`). |

**Never stop.** Run the procedure end-to-end, defer what you can't decide, block what you must not
do, and return the structured result (§9). The orchestrator owns global `D-`/`B-`/`R-` id numbering —
propose decisions with local placeholders; it reconciles `DECISIONS.md`.

---

## 3. Procedure overview

```
3a. Extract technical drivers from the PRD + read any optional preferences/constraints (§3.1) —
    the structured input to every later step
3b. Choose the infra/compute/storage layer on merit — Cloudflare where it WINS, alternatives where
    it doesn't fit (§4); never assume CF
3c. Select third-party vendors by merit per capability — payments, auth, email/SMS, DB, blob, search,
    analytics (§4.3): honor pins, else compare 2–3 real candidates on fit → cost → ease
3d. Put replaceable vendors behind a narrow abstraction wired by config (§4.4) — reversible, no rewrite
3e. Select languages & frameworks by fit (§5)
3f. Choose dependencies license-aware (§6) — record + flag every license
3g. Build the ~$0 MVP cost model + name the cost cliffs (§7) — pricing LIVE-VERIFIED
3h. Write docs/STACK.md (§8.1) + one ADR per major decision incl. each vendor (§8.2)
3i. Run the stack-fit / cost / license / vendor self-audit (§8.3) against the GATE — fix, then return
3j. Return the structured result (§9)
```

These map 1:1 onto the eight-step procedure in `DESIGN.md` §8 (drivers+preferences → infra on merit →
vendors on merit → abstraction → languages/frameworks → license-aware deps → ~$0 cost model →
STACK.md + ADRs), then the gate self-audit and the structured return.

### 3.1 Step 1 — Extract the technical drivers (do this first, write it down)

Read `definition.md` (and `roadmap.md`) and extract a **driver table** — this is the structured
bridge from "what the product needs" to "what to build it on." Pull each driver from a specific PRD
section; if the PRD is silent, infer the most likely value and tag it `(assumed)`.

| Driver | Where it comes from (PRD) | Why it decides the stack |
|--------|---------------------------|---------------------------|
| **Surfaces** | §1/§4/§5 functional reqs — "web dashboard", "public REST API", "CLI", "iOS app", "browser extension" | Each surface needs a runtime + framework. Native mobile, desktop, and extensions force non-CF, non-web choices. |
| **Scale at launch** | §6 non-functional (e.g. "500 concurrent users", "10k requests/day") + §7 success metrics | Sets whether free tiers suffice and where the first cost cliff lands. MVP scale is almost always tiny. |
| **Data shape** | §5 requirements + §9 dependencies — relational? document? key-value? blobs/files? full-text search? vector/embeddings? time-series? | Picks the datastore(s). "Users, orgs, and their relations" → relational. "Upload and serve audio/video/images" → object storage. "Semantic search" → a vector store. |
| **Relational complexity** | data shape, above — how many related entities, joins, transactions, reporting queries | Light relational fits D1 (SQLite); **heavy relational/OLAP/complex joins/transactions** push to Postgres (§4.2). This is the single most common reason to leave the CF datastore lineup. |
| **Realtime / stateful** | §5 — live collaboration, presence, chat, multiplayer, websockets, per-entity coordination | → Durable Objects (CF) or a dedicated realtime service. Absent → skip; don't add complexity nobody asked for. |
| **Async / background work** | §5 — "send a digest", "process uploads", "scheduled jobs", fan-out | → Queues + Cron Triggers (CF), or a job runner elsewhere. |
| **AI / ML** | §5 — inference, embeddings, transcription, image gen, RAG | Light/standard models → Workers AI (CF). **ML-heavy** (custom models, training, heavy Python ML libs, GPU jobs) → Python service off-platform (§4.2). |
| **Auth model** | §5/§6 — anonymous, email/password, OAuth/SSO, magic link, multi-tenant orgs, RBAC | Decides the auth library/service (§6). Compliance (below) can constrain it. |
| **Compliance / regulatory** | §6 + §8 constraints — HIPAA, PCI-DSS, GDPR, SOC 2, COPPA, data residency | Can **forbid** certain regions/vendors, mandate encryption/audit, or force a BAA-capable provider. A hard constraint here overrides the ~$0 default. |
| **Budget ceiling** | §8 constraints — explicit budget, or silence | Default **~$0 MVP** when silent. An explicit ceiling tightens which paid tiers are even on the table. |
| **Distribution surface** | §1 — is the *code itself* shipped/distributed (CLI on npm, a library, an installable app, an extension), or only operated as a hosted service? | Determines how strict the **license audit** (§6) must be: code that is *distributed* inherits dependency-license obligations far more strictly than a server you merely operate. |
| **Vendor-able capabilities** | §5 functional reqs — "take payments / subscriptions", "sign-in with Google / SSO", "send transactional email or SMS", "full-text or semantic search", "product analytics" | Each commodity capability the PRD names becomes a **capability category** to fill by **merit-based vendor selection** (§4.3) — not by a reflex favorite. Enumerate them here so none is missed. |

Also fold in the **optional preferences/constraints** (§2): a pinned vendor, a region/residency rule,
an open-source bias, a budget ceiling, or an "avoid X" exclusion each acts as a driver (or a filter on
one) and must be carried into the relevant selection below.

Write this table into `STACK.md` §1 verbatim (filled in). Everything downstream cites it. If a driver
is `(assumed)`, it also belongs in `STACK.md` §2 assumptions and, if it's a real fork, as a
`[[DECISION D-NNN]]`.

---

## 4. Map drivers → infrastructure & vendors (everything chosen on merit)

This section makes its choices on **merit, never by default**:

- **§4.1–§4.2 — the infra/compute/storage layer.** Cloudflare is a strong candidate and a frequent
  winner here, but it has to *win*, not be assumed.
- **§4.3 — third-party vendors per capability** (payments, auth, email/SMS, DB, blob, search,
  analytics). Each capability gets a real 2–3-candidate comparison, not a reflex favorite.
- **§4.4 — abstraction layers** so a replaceable vendor choice is reversible without a rewrite.

**The infra/compute/storage layer — Cloudflare must *win*, not be assumed.**
Cloudflare is a **strong candidate** for this layer: it scales to zero, has a generous always-free
tier, and co-locates compute + data + storage on one edge platform — which is exactly the ~$0-MVP,
low-ops profile this pipeline targets. That makes it a *frequent winner*, **but it is a candidate, not
a default.** Evaluate it the same way you evaluate any vendor (§4.3 criteria): pick a CF primitive
when it genuinely wins on **fit → MVP-scale cost → ease** for the driver; reach for an alternative the
moment a driver lands outside CF's sweet spot (§4.2), and honor any pinned/avoided-platform preference
or residency constraint from §2 first. Never bend a requirement to fit the platform, and never select
CF merely because it is the habitual choice — record *why it won* (or didn't) in the runtime/hosting
ADR.

> **Anti-staleness (critical):** the product names, free-tier limits, and prices below are a snapshot
> **verified 2026-05-30** and are included so this procedure cites *real, current* services. They are
> **not** authoritative for a live run. Before writing them into `STACK.md`, you **must** re-verify
> each number you cite against the live vendor page or `mcp__…__search_cloudflare_documentation`
> (§7.1). Cloudflare ships changes weekly. Treat the numbers here as "what to look up," not "what to
> trust."

### 4.1 The Cloudflare lineup → driver map

| Driver | Cloudflare primitive | Fit notes |
|--------|----------------------|-----------|
| Web app / SSR / static site + edge compute | **Workers** (with Static Assets), or **Pages** for static/JAMstack | Workers is now the recommended home for full-stack apps (Pages remains fine for static/preview-per-PR). A framework (Next.js, Astro, SvelteKit, Remix) deploys onto Workers via its adapter or the Workers Vite plugin. |
| Edge API / HTTP services | **Workers** (+ a router like **Hono**) | Workers *are* the API runtime; Hono adds routing/middleware. |
| Light–moderate relational data | **D1** (SQLite at the edge) | Great for users/orgs/posts/relations at MVP scale. Not for heavy joins, large datasets, or OLAP — see §4.2. |
| Cache / config / sessions / feature flags / rate-limit counters | **KV** (eventually-consistent key-value) | Read-heavy, tolerant of eventual consistency. Not a primary datastore for relational data. |
| Blobs: images, audio, video, user uploads, backups, large files | **R2** (S3-compatible object storage) | **Zero egress fees** is the headline advantage over S3. Use for any "store and serve files" requirement. |
| Realtime, stateful coordination, websockets, presence, per-entity consistency | **Durable Objects** (single-threaded stateful actors, with SQLite storage) | The CF answer to "I need one authoritative coordinator per room/doc/user." On the **free plan only SQLite-backed DOs** are available. |
| Async jobs, fan-out, decoupling, retries | **Queues** (+ **Cron Triggers** for scheduled work) | Producer/consumer with guaranteed delivery. Queues reached the **free plan in Feb 2026**. |
| AI inference: LLMs, embeddings, transcription, image gen | **Workers AI** (+ **Vectorize** for vector search, **AI Gateway** for caching/observability/rate-limiting across providers) | Standard hosted open models. For custom/large models or training → §4.2. |
| Connect Workers to an **existing** Postgres/MySQL over TCP | **Hyperdrive** (connection pooling + edge caching) | The bridge when you choose external Postgres (§4.2) but still want Workers as the compute layer. |
| Workflows / durable multi-step execution | **Workflows** (durable execution on Workers) | For long-running, multi-step, ret-on-failure orchestrations. |
| Per-PR preview deploys | **Pages** (or Workers preview URLs) | Useful when the PRD/roadmap implies review apps. |

**Common web MVP shape when CF wins the infra comparison** (where many concept→app runs land, *after*
CF has won §4.3-style on fit/cost/ease — not a default to reach for blind): **Workers + a framework on
Static Assets** for the surface, **D1** for relational data, **KV** for sessions/config, **R2** for
any uploads, **Workers AI** only if the PRD asks for inference, **Queues + Cron** only if there's
async work. Add Durable Objects *only* when a realtime/stateful driver demands it. If a §2 preference
pins a different platform or a driver in §4.2 rules CF out, this shape does not apply — choose the
winner instead.

### 4.2 Where Cloudflare does NOT fit — choose the alternative (decision rules)

Reach for a non-CF component when a driver crosses one of these lines. Each becomes its own ADR with
the trade-off recorded.

| Driver crosses this line | Don't force CF — choose | Rationale |
|--------------------------|-------------------------|-----------|
| **Heavy relational / complex joins / strong transactions / OLAP / >~a few GB hot data / advanced SQL (CTEs, window fns at scale), pgvector** | **Postgres** — **Neon** or **Supabase** (serverless, scale-to-zero, free tier), reached from Workers via **Hyperdrive** | D1 (SQLite) is excellent for light relational but is not a heavy OLTP/OLAP engine. Postgres is the boring, correct choice for rich relational workloads. |
| **Native mobile app** (PRD names iOS/Android as a surface) | **Swift/SwiftUI** (iOS), **Kotlin/Jetpack Compose** (Android), or a cross-platform RN/Expo/Flutter app — backed by a CF Workers API | CF has no native-mobile runtime. The *backend* can still be CF; the app cannot. |
| **Desktop app** | **Tauri** (Rust+web, light) or **Electron** (heavier) | Same: CF is not a desktop runtime. |
| **ML-heavy** (custom models, training, GPU, heavy Python ML stack, large/proprietary models) | A **Python** service (FastAPI) on a container/GPU host, or a managed inference API; Workers AI only for the standard-model slice | Workers AI covers hosted open models, not arbitrary Python ML or training. |
| **Long-running compute** (minutes–hours per request, heavy CPU/RAM, ffmpeg/video transcode, large batch) | A **container/VM** worker (Cloudflare Containers if it fits, else a small container host) triggered via Queues | Workers have CPU-time limits per invocation; sustained heavy compute belongs in a container. |
| **A commodity capability CF doesn't natively provide** that the PRD requires (payments/billing, transactional email/SMS, managed full-text/semantic search, third-party auth/SSO, product analytics) | The vendor that **wins the merit comparison in §4.3** for that capability, integrated from Workers | Don't reimplement a commodity, and don't reflex-pick the famous name — run §4.3. Record the choice + comparison as an ADR (Stage 3 writes the integration contract). Provisioning/keys are **blocked** (§7). |
| **A compliance/residency rule** that CF's model can't satisfy as needed | The provider/region that can (and document the constraint) | A hard compliance/residency constraint (often from a §2 preference) overrides the ~$0 default. |

When you do leave CF for one component, **keep the rest CF where it still wins** (e.g. Postgres on Neon
or Supabase + Hyperdrive — itself chosen by §4.3 — but Workers for compute and R2 for blobs). A hybrid
is normal and good; a wholesale jump off CF should be justified by *multiple* drivers, recorded in an
ADR.

---

### 4.3 Select third-party vendors by merit (no baked-in favoritism)

For **every commodity capability** the PRD names that isn't covered by the infra layer above —
**payments, auth/SSO, transactional email/SMS, the primary database, blob storage, search, analytics,
and the like** — pick the vendor on **merit, not by reflex**. There is **no default winner**: not
Stripe for payments, not Neon over Supabase (or vice versa), not WorkOS over Clerk, not Resend over
Postmark. Each is a fresh comparison driven by *this* PRD.

**Per-capability procedure:**

1. **Honor a pin first.** If a §2 preference pins a vendor for this capability, adopt it: record in
   the ADR that it was *pinned* (not competed), and still note why it fits and what it costs. Skip the
   comparison for that one capability only. Likewise apply any "avoid X" exclusion and any
   region/residency filter before enumerating.
2. **Enumerate 2–3 REAL, current candidates** — actual named products you have verified exist
   (live-verify per §7.1, same discipline as pricing; don't list a vendor from stale memory). Examples
   of the *kind* of candidate set (illustrative, **not** a ranking — re-derive per PRD):
   - Payments / billing → Stripe · Paddle (merchant-of-record) · Lemon Squeezy (MoR)
   - Auth / SSO → Clerk · WorkOS · Auth0 · Supabase Auth · a self-hosted option (e.g. Keycloak)
   - Transactional email → Resend · Postmark · SendGrid · Amazon SES
   - SMS / messaging → Twilio · MessageBird · Amazon SNS
   - Primary relational DB → Neon · Supabase · PlanetScale · Turso (+ Cloudflare D1 as the infra-layer option)
   - Blob / object storage → Cloudflare R2 · Amazon S3 · Backblaze B2
   - Search → Typesense · Meilisearch (self-hostable) · Algolia · Elastic/OpenSearch
   - Analytics → PostHog · Plausible · Umami (self-hostable) · GA4
3. **Score each candidate on the merit criteria, in this priority order:**

   | Priority | Criterion | What "wins" looks like |
   |----------|-----------|------------------------|
   | 1 | **Fit** | Actually covers the PRD requirement (and the Phase-1 roadmap), with the integration model the surfaces need. A vendor that doesn't fit is out regardless of price. |
   | 2 | **Lowest MVP-scale cost** | Cheapest at the §3.1 launch scale — ideally a free tier that scales to zero (same ~$0-MVP target and cost-cliff discipline as §7). |
   | 3 | **Easiest infrastructure** | Least operational burden / simplest integration from the chosen compute layer (managed > self-run for a solo/unattended build, unless an open-source bias or cost says otherwise). |
   | + | **Regional / residency fit** | Can serve the required regions and satisfy any data-residency constraint (§2). A hard residency rule is a filter, not a tie-breaker. |
   | + | **License / lock-in** | Permissive/self-hostable and low-lock-in preferred (esp. under an open-source bias); proprietary lock-in is allowed only when it clearly wins overall — and is then a logged, reasoned `[[DECISION]]`. |

4. **Pick the winner and record the comparison in an ADR** as an overridable
   `[[DECISION D-NNN: <capability> = <winner> over <runners-up> because <fit/cost/ease verdict>]]`.
   The ADR's "Alternatives considered" table *is* the candidate scoring (§8.2). Add the vendor to
   `STACK.md` §2 (stack overview) and, if it ships client code or a runtime SDK, screen that SDK's
   license in §6.
5. **Never provision.** Choosing a vendor never creates an account, key, or paid plan — those stay
   **`[[BLOCKED B-NNN]]`** with a placeholder (`.env.example` key name, config stub), exactly as §7
   requires. The decision is "we will use vendor X"; the provisioning is the human's.

A genuinely best-fit proprietary vendor with real lock-in is **acceptable** — the rule is not "always
avoid lock-in," it's "lock-in must be *earned* by winning the comparison and *recorded* as a reasoned
decision, never slid in as a default."

### 4.4 Put replaceable vendors behind an abstraction (reversible by config)

A merit-based choice is only truly reversible if swapping the vendor doesn't mean a rewrite. For every
**replaceable** vendor — the classic swappable commodity services: **payment provider, mailer, SMS
sender, auth provider, blob store, search** — define a **narrow internal interface (a port)** and wire
the concrete vendor behind it as an **adapter selected by config/environment**:

- Define the capability as a small interface the app depends on, e.g. `PaymentProvider`, `Mailer`,
  `SmsSender`, `AuthProvider`, `BlobStore`, `SearchIndex` — only the operations the app actually uses,
  not the vendor's whole SDK surface.
- Implement one adapter for the chosen vendor; keep the vendor's SDK import **inside** that adapter so
  vendor types never leak into business logic.
- Select the adapter by config (an env var / a small factory), so changing vendors is a config + one
  new adapter, not a cross-codebase edit.
- Note in the vendor's ADR that it sits behind interface `<Name>`, naming the swap path.

**Be pragmatic — match effort to swap-likelihood:**

| Abstract it | Maybe don't |
|-------------|-------------|
| Classic swappable services (payments, email/SMS, auth, blob storage, search) — **always** put behind a port; they are the things most likely to be re-competed or replaced. | A **deeply-integrated datastore** (e.g. Postgres-specific schema, SQL, migrations, pgvector) where a thin "DB interface" would be a leaky, low-value abstraction. A heavy ORM/data-access layer already provides the practical seam; a full vendor-neutral DB port usually isn't worth it. Record the deliberate non-abstraction in the datastore ADR. |

The goal is reversibility *where it's cheap and likely to matter*, not abstraction for its own sake.
Stage 3 will write the actual interface/adapter contracts; here you **decide and record** which
vendors sit behind which port, so the implementation builds it that way from the start.

---

## 5. Select languages & frameworks by fit

Choose the language/framework per surface from the driver table — fit first, then ecosystem maturity,
then the ~$0/low-ops bias. Defaults below are sensible starting points, not mandates; deviate when a
driver justifies it and record it. (The "on CF / on Workers" entries assume CF won the infra
comparison in §4; if it didn't, keep the language/framework choice and retarget it to the platform
that won.)

| Surface / need | Default | When to deviate |
|----------------|---------|-----------------|
| Web app (SSR/SSG/SPA) on CF | **TypeScript** + **Next.js** (App Router, on Workers) — or **Astro** (content-heavy) / **SvelteKit** / **Remix** | Pick by app type: content site → Astro; rich app → Next.js/SvelteKit. All deploy to Workers via adapter/Vite plugin. |
| Edge API / backend on Workers | **TypeScript** + **Hono** | Hono is the de-facto Workers router (lightweight, typed, middleware). |
| Data-access layer (with D1 or Postgres) | **Drizzle ORM** (typed, light, SQL-first) | Kysely (query-builder) or Prisma (heavier; verify edge/Workers support) if a driver calls for it. |
| CSS engine / styling | **Tailwind CSS** (utility-first, zero-runtime) — or **vanilla-extract** / **CSS Modules** (typed, build-time) / **Panda** (recipes) | Pick on merit per the project: utility-first vs. authored CSS, build-time vs. runtime, design-token needs. |
| UI primitive / component library | **Radix Primitives** (+ **shadcn/ui**) for accessible unstyled primitives — or **Ark UI**, another headless kit, or **none** (author components directly) | Choose by fit: a headless/primitive kit when accessible interactive components are needed; none for a small or fully bespoke UI. |
| CLI tool | **TypeScript** (Node) for a JS-ecosystem tool; **Go** or **Rust** for a fast, single-binary, dependency-free CLI | Go/Rust when distribution wants one static binary and no runtime. |
| Native iOS / Android | **Swift/SwiftUI** / **Kotlin/Compose** (§4.2) | Cross-platform (Expo/RN, Flutter) if the PRD wants one codebase for both. |
| ML-heavy service | **Python** (FastAPI) (§4.2) | — |
| Performance-critical / systems component | **Rust** | Only when a real driver (latency, binary size, memory) justifies the cost of a second language. |

**Bias toward one language across the stack** for a solo/unattended build: a TypeScript web app + a
TypeScript Workers API + Drizzle shares types, tooling, and mental model end-to-end. Introduce a
second language (Python, Go, Rust, Swift) **only** when a driver in §3.1/§4.2 forces it — and record
that as a `[[DECISION D-NNN]]` plus an ADR, because every extra language is ongoing cost.

The **CSS engine / styling** and **UI primitive library** rows are consumed by the Design stage:
`04b-design.md` §4.1 reads the chosen CSS engine from `STACK.md`, so a web surface must pick both here
(record each as a `[[DECISION D-NNN]]`) rather than leaving the styling layer unspecified.

Pin a **runtime/toolchain baseline** in `STACK.md` (e.g. Node LTS for tooling, the Workers runtime
compatibility date, a package manager) so Stage 3/5 build against a known target rather than "latest."

---

## 6. Choose dependencies — license-aware (a shipped product must not inherit a landmine)

For **every** dependency you lock into `STACK.md` (framework, ORM, router, auth lib, UI kit, key
utilities), record its license and screen it. A product meant to ship must not unknowingly take on a
copyleft or commercial obligation.

### 6.1 License tiers

| Tier | Licenses | Action |
|------|----------|--------|
| ✅ **Permissive — prefer** | MIT, Apache-2.0, BSD-2/3-Clause, ISC, Unlicense, 0BSD, MPL-2.0 (weak/file-level copyleft — usually fine) | Use freely. Prefer these. (MPL-2.0 is acceptable but note it: changes to MPL files must stay open.) |
| ⚠ **Copyleft / restrictive — flag** | **GPL-2.0/3.0**, **LGPL** (linking nuances), **AGPL-3.0** (network-use copyleft — the riskiest for a hosted service) | **Flag loudly.** For a *distributed* product (CLI/library/app/extension) GPL/AGPL can force your own code open. For a *hosted service*, **AGPL** still triggers on network use. Find a permissive alternative. If none exists and the dep is essential, it requires an explicit, logged **`[[DECISION D-NNN]]`** acknowledging the obligation — the gate will not pass a disallowed license in the distributed surface otherwise. |
| ⚠ **Source-available / commercial — flag** | **SSPL** (e.g. some MongoDB/Elastic-era licenses), **BSL/Elastic License**, **commercial / "free for non-commercial"**, **Creative Commons NC** on assets | **Flag.** These are not OSI-permissive and frequently bar the intended commercial/SaaS use. Treat like copyleft: find an alternative or log an explicit accept-the-terms `[[DECISION]]`. |
| ❌ **Unknown / unlicensed / custom** | no `LICENSE`, "all rights reserved", a bespoke license | Treat as **unusable** until verified. Do not lock a dependency whose license you can't establish; pick a clearly-licensed alternative, or `**OPEN:**` it. |

### 6.2 How to screen (autonomous)

1. For each locked dependency, determine the license from its package metadata / repo `LICENSE` (use
   context7 or the package registry page; for npm, the `license` field). Don't guess from memory —
   licenses change between major versions (the Sentry SDK, MongoDB, Elastic, Terraform, Redis, etc.
   have all re-licensed).
2. Record `name @ version — SPDX-id — tier` in `STACK.md`'s dependency table (§8.1).
3. **Weight the audit by distribution surface (§3.1):** if the *code is distributed* (CLI/library/
   app/extension), GPL/AGPL/SSPL in a runtime dependency is a **blocker**; for a *hosted-only*
   service, AGPL is still a blocker (network-use copyleft) while GPL of a non-modified, separately-
   running tool may be tolerable — but still flag it.
4. Any ⚠/❌ dependency that is genuinely the best fit and has no permissive equivalent → keep it
   **only** behind an explicit `[[DECISION D-NNN: accept <license> for <dep> because <reason>]]` so the
   human ratifies the obligation. Otherwise swap to the permissive alternative and note the swap.
5. Prefer, all else equal, the permissively-licensed option — and prefer fewer, well-maintained deps
   over many marginal ones (smaller license surface, smaller supply-chain surface).

---

## 7. The ~$0 MVP cost model + cost cliffs (pricing live-verified)

The target is a stack that **runs the MVP at ≈ $0/month** by living inside always-free tiers and
scaling to zero — *and* an honest map of **where each service starts to bill** (the cost cliff) so a
future maintainer is never surprised.

### 7.1 Live-verify every number (no stale prices — ever)

Pricing and free-tier limits are the most volatile facts in this whole stage. For **every** specific
number you put in `STACK.md`:

1. Fetch the **current** vendor page (`WebFetch`) or, for Cloudflare, query
   `mcp__…__search_cloudflare_documentation` / the CF pricing docs. Do **not** trust the snapshot in
   §7.3 or any training-era memory for a specific price or limit.
2. Cite the source URL and the **date verified** next to the number in `STACK.md`.
3. If you cannot verify a number live, **do not state it as fact** — hedge (`as of <source date>`) and
   add `**OPEN:** verify current pricing/limit for <service> before relying on it`.

### 7.2 Build the cost model

In `STACK.md` §4, for each service in the stack, record: **free-tier allowance**, **expected MVP
usage** (tie it to the §3.1 scale driver), whether MVP fits free (target: yes), the **cost cliff**
(the metric + threshold at which billing begins), and the **first paid step** (e.g. "Workers Paid
$5/mo unlocks …"). A worked example:

| Service | Free allowance (verify live) | MVP usage (from scale driver) | Fits free? | Cost cliff (metric → threshold) | First paid step |
|---------|------------------------------|-------------------------------|------------|----------------------------------|-----------------|
| Workers | 100k requests/day | ~5k req/day at launch | ✅ | requests/day > 100k → billing | Workers Paid $5/mo: 10M req/mo incl., +$0.30/M |
| D1 | 5 GB storage; 5M rows read/day; 100k rows written/day | small dataset, light writes | ✅ | rows read/day > 5M **or** storage > 5 GB | included in Workers Paid; then usage-based |
| KV | 1 GB; 100k reads/day; 1k writes/day; 1k deletes/day; 1k lists/day | sessions/config, low write volume | ✅ | writes/day > 1k (the tightest free limit) | usage-based on Paid |
| R2 | 10 GB-month; 1M Class A ops/mo; 10M Class B ops/mo; **zero egress** | a few GB of uploads | ✅ | storage > 10 GB-mo **or** Class A ops > 1M/mo | usage-based; egress stays free |
| Durable Objects | SQLite-backed only on free; 5 GB total DO storage | only if a realtime driver exists | ✅ if used sparingly | DO storage > 5 GB; KV-backed DOs need Paid | Workers Paid for KV-backed DOs + higher limits |
| Queues | 10k operations/day (read+write+delete) | only if async work exists | ✅ | operations/day > 10k | usage-based on Paid |
| Workers AI | 10,000 Neurons/day | only if inference exists | ✅ for light use | Neurons/day > 10k | usage-based per model |

(For non-CF components and **every third-party vendor chosen in §4.3**, add a row with the same
columns: e.g. Neon/Supabase free tier (scale-to-zero Postgres) → cliff at the free storage/compute
ceiling; a transactional-email vendor → cliff at its free monthly send cap; a payments processor →
its per-transaction fee (no free "tier" but ~$0 at zero volume); an auth vendor → cliff at its
free-MAU ceiling; analytics → its free-event cap. **Verify each live**, same discipline. The
MVP-scale-cost criterion that picked the vendor in §4.3 and this cost row must agree — if a vendor's
free tier is already exceeded at MVP scale, that is the §8.3 cost-cliff failure.)

> **Snapshot for reference only — verified 2026-05-30, re-verify before use (§7.1):** Workers Free =
> 100k req/day; Workers Paid = $5/mo, 10M req incl., +$0.30/M. D1 free = 5 GB, 5M rows read/day, 100k
> rows written/day. KV free = 1 GB, 100k reads/day, 1k writes/day, 1k deletes/day, 1k lists/day. R2
> free = 10 GB-month, 1M Class A/mo, 10M Class B/mo, **zero egress**. Durable Objects: free plan =
> SQLite-backed only, 5 GB DO storage cap. Queues: on the free plan since Feb 2026, 10k ops/day.
> Workers AI free = 10,000 Neurons/day. Daily free limits reset 00:00 UTC. *(Sources: CF Workers
> pricing & limits docs, D1/Durable Objects/Queues pricing docs, CF developer-platform plans page —
> all fetched 2026-05-30.)*

### 7.3 Cost-optimisation rules

- **Prefer scale-to-zero**: every chosen service should cost $0 at idle. A service that bills just for
  existing (a provisioned VM, an always-on managed DB without a free idle tier) needs justification.
- **Stay inside one paid step**: if the MVP needs *anything* paid, prefer a stack where a **single**
  Workers Paid ($5/mo) unlocks most of what's needed, rather than five separate paid SaaS bills.
- **Name the *tightest* cliff** per service (e.g. KV's 1k writes/day is far tighter than its 1 GB
  storage) — that's the limit that actually bites first.
- A cost cliff that the **MVP-scale usage already exceeds** is a **gate failure** (§8.3): either
  re-scope to a free-fitting option or log it as an accepted `[[DECISION]]` with the expected bill.

---

## 8. Write the artifacts

### 8.1 `docs/STACK.md`

Use the contract shape (status header → intro → numbered sections → files → open questions; style
rules from `03-contracts.md`/the contract template: imperative present tense, no "we", no marketing
voice, define jargon inline, numbered sections, tables for matrices, relative-path cross-links). Every
section gets real content or a marked `**OPEN:**` — never silent filler.

```markdown
# Technology Stack: {Product Name}

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-NNN](../TICKETS.md)

{One paragraph: the chosen stack in a sentence (e.g. "A TypeScript stack on Cloudflare Workers
(chosen on cost/ease), D1 for relational data and R2 for media, with payments via {winner} and email
via {winner} — each vendor chosen on merit and held behind a config-swappable adapter"), and that
this doc is the single source of truth for stack, vendors, and cost. Cross-link the ADRs
([adr/0001-…](./architecture/adr/0001-…)).}

---

## 1. Technical drivers (from the PRD)
{The filled-in §3.1 driver table. Each row cites the definition.md section it came from; (assumed)
drivers are flagged. This is the rationale spine for every choice below.}

---

## 2. Stack overview & assumptions

**Infra / platform / language layer** (chosen on merit — CF entries won §4's comparison, they are not
defaults):
| Layer | Choice | Version/baseline | License | ADR |
|-------|--------|------------------|---------|-----|
| Runtime / hosting | Cloudflare Workers *(won on cost/ease)* | compat-date YYYY-MM-DD | — | [0001](./architecture/adr/0001-runtime-hosting.md) |
| Web framework | Next.js (App Router) | {ver} | MIT | [0002](...) |
| API router | Hono | {ver} | MIT | [0002](...) |
| Relational store | D1 | — | — | [0003](...) |
| ORM | Drizzle | {ver} | Apache-2.0 | [0003](...) |
| Object storage | R2 | — | — | [0003](...) |
| … | … | … | … | … |

**Third-party vendors (chosen by merit — §4.3):** one row per capability the PRD needs. `Chosen on`
is `fit/cost/ease` (or `pinned` if a §2 preference fixed it); `Behind abstraction` names the §4.4 port
(or `n/a` with the reason).
| Capability | Vendor chosen | Candidates compared | Chosen on | Behind abstraction | ADR |
|------------|---------------|---------------------|-----------|--------------------|-----|
| Payments | {winner} | {2–3 real candidates} | fit/cost/ease | `PaymentProvider` | [00NN](...) |
| Auth / SSO | {winner} | {candidates} | fit/cost/ease | `AuthProvider` | [00NN](...) |
| Transactional email | {winner} | {candidates} | fit/cost/ease | `Mailer` | [00NN](...) |
| Primary DB (if not infra-layer) | {winner} | {candidates} | fit/cost/ease | n/a — deep integration (§4.4) | [00NN](...) |
| … | … | … | … | … | … |

**Assumptions (inferred in lieu of a stakeholder) & honored preferences:** {every (assumed) driver and
inferred choice; every §2 preference that was honored (pinned vendor, region, open-source bias, budget,
avoid-X) and how it shaped a choice; each significant inference also has a `[[DECISION D-NNN]]` and an
Open question.}

---

## 3. Component & vendor selection rationale
{Per major component AND per vendor: what it is, which driver/capability it serves, why this over the
alternatives. For the infra layer, say why CF won (or, where it didn't, cite §4.2 and the ADR). For
each vendor, summarize the §4.3 verdict — the candidates compared and why the winner won on
fit → cost → ease (+ region, license/lock-in) — or note it was pinned by a §2 preference. Name which
vendors sit behind a §4.4 abstraction and which deliberately don't.}

---

## 4. Cost model (~$0 MVP) & cost cliffs
{The filled-in §7.2 table — free allowance, MVP usage, fits-free, cost cliff, first paid step — with
every number citing a live source URL + date verified (§7.1). State the expected MVP monthly cost
(target ≈ $0) and the single most likely first cliff.}

---

## 5. Dependencies & licenses
| Dependency | Version | License (SPDX) | Tier | Notes |
|------------|---------|----------------|------|-------|
| next | {ver} | MIT | ✅ permissive | — |
| {dep} | {ver} | {spdx} | {✅/⚠/❌} | {flag + alternative considered, or the accept-decision id} |

{State the distribution surface (§3.1) and therefore how strict this audit is. Any ⚠/❌ kept must
reference its `[[DECISION D-NNN]]`.}

---

## 6. Local dev & deploy posture (no provisioning)
{How it's run locally (e.g. `wrangler dev`); the `wrangler.toml` bindings with PLACEHOLDER ids;
`.env.example` keys (names only, never real secrets) — **including a placeholder key per chosen vendor**
(e.g. `STRIPE_SECRET_KEY=`, `RESEND_API_KEY=`). State plainly that account creation, real secrets,
domain registration, **signing up for any chosen vendor**, and deploy are BLOCKED and queued in
DECISIONS.md — never done here.

**No secrets/vendors → no `.env.example` (deliberate negative rule).** A project with **zero vendors
and zero secrets** (e.g. a pure CLI or library with no third-party keys and nothing to configure at
runtime) legitimately has **no `.env.example`** — there are no placeholder keys to put in it. In that
case do **not** invent the file; instead state the absence here as an explicit negative rule (e.g.
"No `.env.example`: this project uses no secrets or third-party vendors, so there is nothing to
template"). This is a recorded decision, not an omission — the stage-7 audit must **not** flag the
missing `.env.example` when STACK.md states this.}

---

## 7. Open questions
- **{Question}** — {what's at stake, what resolves it}. Defer until {trigger}. {≥ 2 items; the
  highest-leverage human-only stack/cost/license calls live here.}
```

### 8.2 ADRs — `docs/architecture/adr/NNNN-<slug>.md`

Write **one ADR per major locked decision** — at minimum: runtime/hosting; primary datastore (and any
secondary store); web/API framework; the language for any non-default surface; **each third-party
vendor chosen per capability in §4.3** (payments, auth, email/SMS, search, analytics, …); and each
significant or license-flagged dependency. Number from `0001` (zero-padded 4 digits) in decision order.

**Each vendor ADR** records the §4.3 comparison: its **"Alternatives considered" table is the
candidate scoring** (the 2–3 real candidates, each rejected with the fit/cost/ease/region/lock-in
reason), its **Decision** is the winner as an overridable `[[DECISION D-NNN: <capability> = <winner>]]`
(or notes it was *pinned* by a §2 preference, comparison skipped), and its **Consequences** name the
§4.4 abstraction the vendor sits behind (or why none) and the `[[BLOCKED B-NNN]]` for its
account/keys. Use the lightweight ADR form (consistent with the contract template's status-header
discipline):

```markdown
# ADR 0001: {Decision title — e.g. "Use Cloudflare Workers as the runtime and host"}

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-NNN](../../TICKETS.md)
> **Date:** {YYYY-MM-DD}  ·  **Deciders:** one-shot stage 2 (autonomous)

## Context
{The driver(s) from STACK.md §1 that force this decision; the relevant PRD constraint. Link them.}

## Decision
{The choice, stated imperatively. "The runtime and host is Cloudflare Workers with Static Assets."
Mark any deferred sub-choice `[[DECISION D-NNN]]`; mark anything not-attempted `[[BLOCKED B-NNN]]`.}

## Alternatives considered
| Option | Why not (for THIS product) |
|--------|----------------------------|
| {alt} | {trade-off — fit, cost cliff, license, lock-in, ops} |

## Consequences
{What this enables and what it commits to: cost cliffs inherited (link STACK.md §4), lock-in, the
license obligation if any, what Stage 3 must wire up, what's now blocked/deferred.}
```

Keep ADRs short and decision-focused (context → decision → alternatives → consequences). They are the
*why*; `STACK.md` is the *what*. Stage 3's system contracts will cite them
(`see [adr/0003-database.md](../adr/0003-database.md)`) — so the slugs must be stable and descriptive.

### 8.3 Self-audit against the GATE (MANDATORY before returning)

Before returning `status:"done"`, run the **stack-fit / cost / license / vendor audit** yourself — it
is the exact gate the orchestrator will re-apply (`00-orchestration.md` §6). Default to skepticism; fix
any failure inline.

| # | Audit question | Fail → fix |
|---|----------------|------------|
| 1 | **PRD coverage** — does the stack satisfy **every** requirement and surface in `definition.md`? Walk §5 line by line; each must map to a component or a chosen vendor. | A requirement with no home in the stack/vendors is a **hard fail**. Add the component (CF or alternative) or run §4.3 for the missing capability, and add an ADR. |
| 2 | **Vendors chosen on merit, honoring preferences** — was every commodity capability (§4.3) filled by a vendor selected on **fit → cost → ease** (+ region, license/lock-in) with the **2–3-candidate comparison recorded in an ADR** as an overridable `[[DECISION]]`? Was every §2 preference (pin / region / open-source / budget / avoid-X) honored, and no reflex favorite (Stripe/Neon/WorkOS/Resend) chosen by default? | **Hard fail.** A vendor with no recorded comparison, a default-favorite picked without competing it, or an ignored stated preference: redo §4.3 for that capability and write/repair the ADR. |
| 3 | **License safety** — is there any GPL/AGPL/SSPL/commercial/unknown license in the **distributed surface** (§6.2), in a dependency *or* a vendor's runtime SDK, not behind an explicit accept-`[[DECISION]]`? | **Hard fail.** Swap to permissive, or add the logged accept-decision. The gate passes only if no disallowed license is unaccounted-for. |
| 4 | **No MVP-scale cost cliff** — does MVP-scale usage (§3.1 scale × §7.2) stay inside every free tier — across both infra **and** chosen vendors — i.e. cost ≈ $0? | A cliff already breached at MVP scale is a **fail** — re-scope to a free-fitting option (re-run §4.3 if it's a vendor) or log an accepted-cost `[[DECISION]]`. |
| 5 | **Replaceable vendors behind an abstraction** — is each classic swappable vendor (payments, email/SMS, auth, blob, search) behind a narrow §4.4 port wired by config, with any deliberate non-abstraction (e.g. a deep DB) recorded with its reason? | A replaceable vendor wired directly into business logic with no port and no recorded reason is a **fail** — define the interface (or record why not) and note it in the ADR. |
| 6 | **No simpler/cheaper option overlooked** — is there a materially simpler or cheaper stack/vendor set that meets the same requirements? (e.g. Postgres where D1 sufficed? Durable Objects where none was needed? a paid vendor where a free one fit? a second language no driver required?) | Simplify. Over-engineering is a real cost; the gate flags a needlessly complex/expensive stack or vendor set. |
| 7 | **Pricing freshness** — is every cited number (infra **and** vendor tiers) live-verified with a source + date (§7.1), with no unverifiable number or non-existent vendor stated as fact? | Re-verify or hedge with `**OPEN:**`. Stale prices or unverified vendors fail the audit. |
| 8 | **Ownership hygiene** — did you avoid touching `01-product/*`, and write only `STACK.md` + `adr/*`? Are all decisions tokenised and all blocks queued (no account, key, or vendor signup provisioned)? | Fix any boundary breach; ensure every `[[DECISION]]`/`[[BLOCKED]]` (incl. each vendor's account/keys) is recorded for the orchestrator. |

Record, for your own triage, **top_weaknesses** (worst gaps, priority order) and
**fit_or_license_risks** (any unmet requirement, a vendor not chosen on merit / with no recorded
comparison / against a stated preference, an unaccepted disallowed license, or a breached MVP cost
cliff — each a hard fail to fix before returning). The orchestrator independently re-runs this audit;
an honest self-audit keeps the improve loop short.

---

## 9. Return the structured result

End by returning **exactly this JSON object and nothing else** (the orchestrator acts on it without
parsing prose):

```json
{
  "stage": "stack_infra",
  "status": "done",
  "artifacts": [
    "docs/STACK.md",
    "docs/architecture/adr/0001-runtime-hosting.md",
    "docs/architecture/adr/0002-web-and-api-framework.md",
    "docs/architecture/adr/0003-datastores.md",
    "docs/architecture/adr/0004-payments-vendor.md",
    "docs/architecture/adr/0005-email-vendor.md"
  ],
  "gate": {
    "ran": true,
    "passed": true,
    "threshold": "all PRD reqs met; each vendor chosen on merit with comparison recorded honoring preferences; no disallowed license in distributed surface unless accepted; no MVP-scale cost cliff; replaceable vendors behind an abstraction",
    "findings": []
  },
  "decisions": [
    { "id": "D-001", "type": "deferred", "summary": "ORM choice Drizzle vs Kysely", "placeholder": "Drizzle" },
    { "id": "D-002", "type": "deferred", "summary": "payments vendor = Stripe over Paddle/Lemon Squeezy (fit/cost/ease), behind PaymentProvider port", "placeholder": "Stripe" },
    { "id": "B-001", "type": "blocked", "summary": "create Cloudflare account + wrangler login + deploy" },
    { "id": "B-002", "type": "blocked", "summary": "create payments-vendor account + obtain API keys" }
  ],
  "notes": "one or two sentences for the logbook"
}
```

Field rules:
- **`status`** — `done` (STACK.md + ADRs written, self-audit clean) · `done_with_concerns` (written,
  but a gate point stayed unresolved behind a flagged human-only decision — e.g. an accepted ⚠
  license, an accepted cost cliff, or a deliberately un-abstracted vendor; explain in `notes`) ·
  `needs_context` (only if the PRD is too empty to extract any defensible driver — rare; prefer a
  logged assumption) · `blocked` (only if a prerequisite is genuinely impossible, e.g. `definition.md`
  absent). **Never** invent a price, hide a license, or fabricate a vendor to reach `done`; an honest
  `done_with_concerns` + a flagged decision is correct.
- **`artifacts`** — `docs/STACK.md` plus every ADR path (project-relative), including one per vendor.
  List them all.
- **`gate`** — your §8.3 self-audit. `ran:true`, `passed` = (all eight checks clear), `findings` = any
  audit point still failing (with evidence) so the orchestrator's improve loop has a target if its
  independent re-audit also flags it.
- **`decisions`** — every deferral (`type:"deferred"` + `placeholder`) and every block
  (`type:"blocked"`) you made — including **each vendor choice** (deferred, with the winner as
  placeholder) and **each vendor's account/keys** (blocked), alongside account creation, deploy, real
  keys, and domain. Provisional ids; the orchestrator reconciles the global sequence and `DECISIONS.md`.
- **`notes`** — one or two sentences for the LOGBOOK (e.g. "TS stack on Workers (CF won on cost/ease),
  D1+KV+R2; payments=Stripe over Paddle/Lemon Squeezy, email=Postmark over Resend/SES — each on
  fit/cost/ease, behind ports; MVP ≈ $0, first cliff = KV 1k writes/day; all deps permissive; CF +
  vendor accounts and deploy blocked.").

The orchestrator's gate (`00-orchestration.md` §6) re-applies this same stack-fit/cost/license/vendor
audit independently: pass → stage `done`; below bar → improve subagent with the findings, re-audit, up
to `max_gate_retries` (default 3), then `flagged` + a RISK. Returning an accurate self-audit keeps that
loop short.
