# Stage 1 — PRD (Product Definition)

> Distilled from: the `prd` skill (`SKILL.md` + `references/research-mode.md` + the 10-dimension
> `prd-quality-rubric.md`) and the `kickstart` contract format (`references/contract-template.md`).
> Re-sync when: the `prd` skill's research procedure or consistency sweep changes, the quality rubric's
> dimensions/threshold change, or `kickstart`'s contract template changes.

This is the procedure a **fresh subagent** follows to produce the product contracts for a one-shot
run. It runs **fully autonomously — there is no human to interview.** Where the source `prd` skill
would stop and ask the user questions, this stage instead **researches, makes a best-effort
inference, and labels it** — deferring any decision it genuinely cannot make (see `08-decisions-ledger.md`).

It combines the strongest of both source skills:
- From **`prd`**: research-by-default enrichment, evidence discipline, clearly-labeled assumptions,
  the feature-matrix synthesis, and the mandatory consistency sweep.
- From **`kickstart`**: the three product contracts are written in the **contract format** (status
  header → numbered sections → files index → open questions → cross-links), with a review ticket
  filed in `TICKETS.md`, so they are format-identical to the rest of the `docs/architecture/` tree.

Read `08-decisions-ledger.md` alongside this file — it defines how to defer (`[[DECISION D-NNN]]`)
vs. block (`[[BLOCKED B-NNN]]`).

---

## 1. Purpose & scope

### 1.1 In scope — this stage is the SOLE OWNER of `docs/architecture/01-product/*`

This stage produces, and exclusively owns, three files:

| File | What it is |
|------|------------|
| `docs/architecture/01-product/definition.md` | The PRD proper: problem, users, value, requirements, metrics, constraints, open questions. |
| `docs/architecture/01-product/roadmap.md` | Value-differentiated phasing (MVP → later phases). |
| `docs/architecture/01-product/market-analysis.md` | The research record: competitors, feature matrix, sentiment, synthesis, sources. |

**Sole-ownership rule (hard boundary).** These three files are **pre-owned by this stage**.
Downstream stages treat them as fixed inputs:
- Stage 2 (`02-stack-infra.md`) reads them to extract technical drivers; it does not edit them.
- Stage 3 (`kickstart`, `03-contracts.md`) references and builds on `01-product/*` but **never
  re-drafts these files and never flags them as gaps.** The clean line of ownership is what prevents
  duplicate/conflicting product specs. If a downstream stage thinks `01-product/*` is wrong, that is
  a RISK for the orchestrator to log — not a license to rewrite this stage's output.

### 1.2 Out of scope

- **Stack, frameworks, infrastructure, cost** — owned by Stage 2; see `02-stack-infra.md`. Do **not**
  pick a tech stack here. Naming a *surface* the product needs ("a web dashboard", "a public REST
  API", "a CLI") is in scope because it is a product requirement; choosing Next.js vs. SvelteKit is not.
- **System/data/design/security/observability contracts** — owned by Stage 3; see `03-contracts.md`.
- **Implementation tickets** beyond the three review tickets this stage files — owned by Stage 4.

---

## 2. Inputs and the autonomy contract

**Input:** the one-line `concept` from run-state (e.g. `"a podcast hosting platform for indie
creators"`). That, plus whatever the web reveals, is all you get. **No user is available** to answer
questions during this stage.

The autonomy contract — apply it every time the source `prd` skill would interview:

| Situation | What `prd` would do | What this stage does instead |
|-----------|---------------------|------------------------------|
| Need to know the problem, primary user, success signal, scope boundaries, or constraints | Ask up to 5 interview questions | **Research it** (§4) and infer a defensible answer; mark every inferred-beyond-evidence claim as an **assumption** in §8 or as `**OPEN:**`. |
| A low-stakes / reversible choice with no single right answer (product name, sample data, a default that doesn't change the architecture, choosing between MVP-equivalent options) | Ask the user | **Pick a sensible placeholder**, mark it inline `[[DECISION D-NNN: <short>]]`, and record it for the orchestrator's `decisions` list. *Examples:* product name, tagline, exact metric targets pre-data. |
| A credential / money / irreversible / outside-world action (account creation, payment, domain purchase, real secrets, deploy, sending real messages) | (never relevant in `prd`) | **Never attempt it.** Mark `[[BLOCKED B-NNN]]`, record it as a `blocked` decision. The PRD almost never needs one of these, but if it surfaces (e.g. "the spec assumes a paid third-party API key exists"), block it rather than inventing a key. |

**ID numbering:** propose decisions with local placeholders; the **orchestrator owns** the global
`D-`/`B-` numbering and reconciles `DECISIONS.md`. In your returned JSON (§9), list each decision you
made with a `summary` and, for deferrals, a `placeholder`. Use the inline token at the use site so a
later `grep` finds it; if you must emit a provisional id inline, the orchestrator will renumber.

**Never stop.** This stage does not return control to a human. It runs the procedure end-to-end,
defers what it can't decide, blocks what it must not do, and returns the structured result.

---

## 3. Procedure overview

```
3a. Frame the concept (one-sentence restatement + category framing) — replaces "confirm understanding"
3b. Research the market (§4): competitor sweep + sentiment mining + feature matrix
3c. Synthesize the droolworthy product (§5): table-stakes + best differentiators + gap-fillers
3d. Write the three contracts (§6) in kickstart contract format
3e. File three review tickets in TICKETS.md (§7)
3f. Consistency sweep + quality self-check (§8) — MANDATORY before returning
3g. Self-score against the 10-dimension rubric (§8.4); if below bar, fix and re-check
3h. Return the structured result (§9)
```

Always run the research pass (§4). Even a richly described concept benefits from grounding, and a
thin concept *requires* it — research is how an autonomous stage substitutes for the interview it
cannot conduct.

---

## 4. Research the market (autonomous enrichment)

This is the `prd` research mode (Mode C), made the default because there is no user to enrich from.
The one rule that makes it work: **ground everything in evidence.** A feature no product offers and
no user asks for is a guess, not a vision. Ambition belongs in the *synthesis* (the combination you
propose), never in invented facts.

### 4.1 Frame the category (before searching)
Write down, one or two lines each:
- **Restatement:** the concept in one precise sentence — what it is, who it's for. This anchors the
  abstraction level (it replaces `prd`'s "confirm understanding" step; there's no user to confirm,
  so you commit to a reading and proceed).
- **The category** and its sub-segments (e.g. podcast hosting splits into hobbyist / professional-
  monetizing / enterprise-network — they want different things).
- **Incumbents to investigate:** name 4–8 *real* products. If you don't know the market, your first
  searches are `"best <category> 2025"` and `"<category> alternatives"` to surface them.
- **User segments** whose sentiment you'll mine.

If the concept is ambiguous across wildly different segments, **do not stop to ask** — pick the most
likely segment given the concept's wording, record the choice as an assumption (§8) and as a
`[[DECISION D-NNN: target segment = <X>]]`, and proceed. (Source `prd` asks one scoping question
here; the autonomous stage substitutes a logged assumption.)

### 4.2 Competitor feature sweep
For each incumbent, find what it actually offers using `WebSearch` / `WebFetch` (pull from product,
pricing, feature, and docs pages, plus comparison/review articles). If a `deep-research` capability
is available and the category is broad, it may be used for the search-and-synthesis legs — but the
feature matrix below is what turns research into a PRD, so build it regardless.

Build a **feature matrix** — features as rows, competitors as columns, ✓ / ✗ / partial in cells. It
mechanically reveals the three categories that drive the PRD. **Apply these classification rules
mechanically before finalizing:**
- **Table stakes** — a feature with ✓ for **≥ half** the competitors analyzed. The PRD *must* include
  these or the product looks broken on arrival. Labeling a common feature as a "differentiator" is the
  most frequent research error — it makes the whole matrix unreliable.
- **Differentiator** — **fewer than half** the competitors offer it **AND** sentiment (§4.3) confirms
  users actively value it. Name the competitor it comes from.
- **Gap** — **≤ 1** competitor does it well **AND** there is documented user demand (a real complaint
  or wish, not an assumption). The richest territory.

### 4.3 Sentiment mining (do not skip)
Features tell you what exists; sentiment tells you what *matters*. Search reviews (G2, Capterra,
Trustpilot, app stores), community threads (Reddit, HN, niche forums), and "X vs Y" discussions. For
each competitor capture **what users love** (validates differentiators worth matching/beating) and
**what users hate / wish existed** (gap candidates + problem-statement fodder).

Honesty discipline:
- **Paraphrase the theme; never fabricate.** "Multiple reviewers complain export is slow" — not an
  invented quote. One short quoted phrase max per source.
- **Theme, don't cherry-pick.** One angry review is not a trend; look for repeated signal.
- **No invented sentiment.** If you can't find what users think about something, write
  `**OPEN:** no clear user sentiment found on <X>` — never manufacture a complaint to justify a feature.

### 4.4 Live-verify volatile facts
Pricing, free-tier limits, commission rates, storage/transcript limits change often and are the most
commonly stale facts. For any specific number or capability you will cite:
1. Fetch the competitor's **current** pricing/feature page directly — do not trust training knowledge
   or third-party comparison articles for specifics.
2. Note the date verified. If you cannot verify live, hedge: "as of <source date>" or
   `**OPEN:** verify current pricing before publishing`.

Cite a source for every notable feature and sentiment theme so each claim is checkable in
`market-analysis.md`.

### 4.5 Pacing within the autonomous run
The source skill surfaces the landscape to the user mid-research. There is no user here, so instead
**write the landscape read into `market-analysis.md` first** (§6.3) — matrix, gaps, the product you'll
propose — then synthesize the PRD from that record. The orchestrator (and the human, post-run) can
inspect `market-analysis.md` to see the reasoning before the synthesis hardened.

---

## 5. Synthesize the droolworthy product

Combine: **all table stakes** + **the best differentiators across the market** + **solutions to the
top documented gaps**. That combination — which no single competitor offers — is exactly why a
potential user would lean in.

Map findings into `definition.md` sections:
- **Problem statement (§1)** ← the dominant frustrations from §4.3. Lead with pain users actually voice.
- **Target users (§2)** ← the segments from §4.1, sharpened by who complains loudest about what.
- **Value proposition (§3)** ← the synthesis sentence: the unique combination you propose.
- **Functional requirements (§5)** ← tag every must-have with provenance (non-negotiable — this is
  the audit trail proving the PRD is grounded, and it makes the MVP-scoping evidence-based):
  - `(table-stakes)` — required to compete
  - `(differentiator: <competitor>)` — a loved feature you're matching/beating
  - `(fills gap: <pain point>)` — solves a documented unmet need from §4.3
- **Roadmap** ← table-stakes + the one or two killer differentiators in Phase 1 (you must be credible
  at launch); deeper differentiators and gap-filling bets phase in later.

**Ambition is allowed; fabrication is not.** Proposing a novel *combination* of real features, or a
fresh take on a documented unmet need, is the job. Inventing a feature a competitor doesn't have, or a
complaint nobody made, is not. When you genuinely don't know, an honest `**OPEN:**` beats a confident
fiction every time.

---

## 6. Write the three contracts (kickstart contract format)

All three files use the contract shape: **status header → one/two-paragraph intro → numbered
sections → files/cross-links → open questions.** Style rules (from `kickstart`): imperative
present-tense; no "we"/"the team"; no marketing voice (this is an internal contract, not a brochure);
define jargon inline on first use; numbered top-level sections (`## 1.`, `## 2.`) so they're
cross-referenceable; tables for enums/matrices; markdown links with relative paths for cross-refs.

Every section gets real content or a clearly-marked `**OPEN:** {question}` — never vague filler,
never a silently skipped section.

### 6.1 `docs/architecture/01-product/definition.md`

```
# Product Definition: {Product Name}  [[DECISION D-NNN: product name — placeholder, needs branding]]

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-001](../../TICKETS.md)

{Two sentences: what it is, who it's for. Concrete enough that a stranger knows what they're reading.}

---

## 1. Problem statement
{The pain/gap/unmet need from the USER's perspective, not the builder's. "Users currently have no
way to..." Ground it in the documented frustrations from §4.3 and cite them.}

---

## 2. Target users
| Persona | Who they are | Core need |
|---------|--------------|-----------|
| {Primary} | {one sentence} | {what they're trying to accomplish} |
| {Secondary, if any} | ... | ... |

Limit to personas that drive core design decisions. Edge cases don't belong here.

---

## 3. Core value proposition
{One paragraph, user's perspective — "[Product] lets you..." What it does that nothing else does, or
does better. This is the §5 synthesis: the unique combination of best-in-class features + solved pains.}

---

## 4. Use cases
Ordered by priority (most critical first):

### 4.1 {Primary use case title}
**User:** {persona} · **Situation:** {context/trigger} · **Action:** {what they do} ·
**Outcome:** {what they achieve}

### 4.2 {Secondary} ...

Keep user-centric ("user uploads a file and gets a result"), not implementation steps.

---

## 5. Functional requirements

### 5.1 Must have (MVP)
- {Capability: "Users can..."} {provenance tag: (table-stakes) | (differentiator: <competitor>) | (fills gap: <pain point>)}

### 5.2 Should have (post-MVP)
- {Requirement}

### 5.3 Won't have (explicitly out of scope)
- {Non-goal + rationale — why it's a deliberate exclusion, not just un-built}

---

## 6. Non-functional requirements
| Attribute | Requirement | Rationale |
|-----------|-------------|-----------|
| Performance | {e.g. key actions < 2s} | {why it matters to users} |
| Security | {e.g. auth required, no PII in logs} | ... |
| Scalability | {e.g. 500 concurrent users at launch} | ... |
| Accessibility | {e.g. WCAG 2.1 AA for public UI} | ... |
| Reliability | {e.g. 99.5% uptime, graceful degradation} | ... |

Omit genuinely inapplicable rows (a CLI has no accessibility row). For non-software products adapt:
"Performance" → "Quality standards", "Scalability" → "Production capacity".

---

## 7. Success metrics
| Metric | Target | Timeframe | Why this metric |
|--------|--------|-----------|-----------------|
| {Primary KPI} | {e.g. 100 active users} | {e.g. 30 days post-launch} | {what it proves} |

Measurable only. "Users will love it" is not a metric. An unknown target is a deferred low-stakes
decision: pick a sensible placeholder, mark `[[DECISION D-NNN: metric target placeholder]]`, and add
`**OPEN:** target provisional — revisit after alpha`.

---

## 8. Constraints & assumptions
- **Technology / Production:** {... — surface-level only; the stack itself is Stage 2's, see [../../STACK.md] once it exists}
- **Timeline:** {...}
- **Budget:** {...}
- **Team:** {...}
- **Regulatory:** {...}
- **Assumptions:** {things treated as true but unverified — EVERY inference made in lieu of an
  interview answer is listed here, explicitly}

Mark genuine unknowns `**OPEN:** {question}`.

---

## 9. Dependencies
- {External services, APIs, platforms relied on}
- {Other systems/features that must exist first; MVP vs. post-MVP integrations}

---

## 10. Open questions
- **{Question}** — {what's at stake, what would resolve it, who decides}. {Defer until <trigger>.}

At least two open questions. Their absence usually means something was assumed rather than decided —
and in this autonomous stage, the highest-leverage human-only decisions belong here so the post-run
human knows exactly what to ratify.
```

### 6.2 `docs/architecture/01-product/roadmap.md`

```
# Product Roadmap: {Product Name}

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-002](../../TICKETS.md)

See [definition.md](./definition.md) for full product context.

---

## 1. Phasing approach
{One paragraph: phases differentiated by the USER VALUE they unlock — not just features added.
"Phase 1 proves core value for solo users; Phase 2 unlocks team collaboration; Phase 3 enables
integrations."}

---

## 2. Phase 1 — {Name, e.g. "Foundation / MVP"}
**Goal:** {the capability or user segment this unlocks}
**In scope:** {user-centric capabilities — MUST equal definition.md §5.1 must-haves}
**Out of scope (deferred):** {what's cut and why}
**Success criteria:** {tied to definition.md §7}
**Rough timeline:** {e.g. 4–6 weeks}

## 3. Phase 2 — {Name}
**Goal / In scope / Timeline** ...

## 4. Phase 3+ — Future vision
{Direction, not commitment. Less detail is intentional — shows room to grow without locking in.}

---

## 5. Open questions
- **{Question}** — {e.g. Phase 2 scope depends on Phase-1 retention signals; revisit after 30 days}
```

### 6.3 `docs/architecture/01-product/market-analysis.md`

```
# Market Analysis: {Category}

> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-003](../../TICKETS.md)
> Research basis for [definition.md](./definition.md). Snapshot as of {today's date}.

---

## 1. Category & segments
{The §4.1 framing.}

## 2. Competitors reviewed
| Product | Positioning | Notable for | Source |
|---------|-------------|-------------|--------|
| {name} | {who it targets} | {what it's known for} | {source URL} |

## 3. Feature matrix
{The §4.2 table: features × competitors, ✓/✗/partial. Mark each row table-stakes / differentiator / gap.}

## 4. User sentiment
### Loved
- {theme} — {which products, source}
### Disliked / wished-for
- {theme} — {which products, source}

## 5. Synthesis → PRD
{How findings map into the PRD: which gaps became requirements, which differentiators were adopted,
what the proposed combination is and why it's compelling.}

## 6. Sources
- {URL — what it supported, date verified}

## 7. Open questions
- **{Question}** — {unresolved market/sentiment uncertainty}
```

---

## 7. File the review tickets

Append three tickets to `docs/TICKETS.md` (format per the project's TICKETS.md template), matching the
status-header references above:

```
### T-001 — Review and ratify product definition
- **Status:** open
- **Area:** product / 01-product
- **Depends on:** none
- **Source contract:** docs/architecture/01-product/definition.md
- **Description:** Human review of the autonomously-drafted PRD. Ratify or correct the assumptions in
  §8, the deferred placeholders (grep `[[DECISION` ), and the open questions in §10. Flip status header
  to ✅ Ratified when done.

### T-002 — Review and ratify product roadmap
- **Status:** open
- **Area:** product / 01-product
- **Depends on:** T-001
- **Source contract:** docs/architecture/01-product/roadmap.md
- **Description:** Confirm phase boundaries match the ratified definition; ratify timelines.

### T-003 — Review and ratify market analysis
- **Status:** open
- **Area:** product / 01-product
- **Depends on:** none
- **Source contract:** docs/architecture/01-product/market-analysis.md
- **Description:** Spot-check the feature matrix and sentiment claims against the cited sources;
  re-verify any pricing/limits flagged `**OPEN:**` before relying on them.
```

If `TICKETS.md` already numbers past T-003 (it shouldn't this early, but to be safe), use the next
free ids and update the three status headers to match. The orchestrator may renumber to keep the
global sequence consistent.

---

## 8. Consistency sweep + quality self-check (MANDATORY before returning)

This is the `prd` consistency sweep, made non-skippable. Read every section of all three files and fix
failures **inline before returning**. This is what keeps the autonomous output trustworthy when no
human reviewed it mid-flight.

### 8.1 Inference discipline
- Every claim beyond what the concept explicitly provided is **either** labeled `**OPEN:**` **or**
  listed as an explicit assumption in `definition.md` §8. "The user will want X" is not a requirement
  unless evidence (§4) supports it. Because this stage had no interview, the §8 assumptions list is
  expected to be substantial — that is correct, not a defect.
- Any requirement specifying implementation detail the concept never implied (specific field names,
  API names, exact thresholds) is flagged as an assumption.

### 8.2 Value-prop / requirement alignment
- Scan the value proposition (§3) for absolute/superlative claims ("instant", "guaranteed", "survives
  intact"). Find the matching requirement — if it's hedged ("where exportable", "when available"), the
  value prop must match. Absolute claim + hedged requirement = contradiction. Fix one.
- Success metrics (§7) must be achievable given MVP scope (§5.1). A metric that needs a §5.2 (post-MVP)
  feature is a defect — flag or move it.

### 8.3 Internal cross-references
- Non-goals (§5.3) must not quietly reappear as features in §5.1/§5.2.
- Roadmap Phase 1 scope must equal §5.1 must-haves — nothing in Phase 1 absent from must-have, nothing
  in must-have deferred to Phase 2.
- Every persona (§2) appears in a use case (§4); no orphaned personas, no use cases for undeclared
  personas.
- Every Mode-C provenance tag is justified by the matrix: a `(differentiator: X)` whose feature is
  table-stakes in the matrix is a classification error — fix the matrix or the tag.

### 8.4 Quality self-check against the GATE rubric
Before returning, self-score the PRD against the **10-dimension rubric** that the orchestrator's gate
will apply (§9). Default to skepticism; a 5 must be earned; every score needs concrete evidence (a
quote/reference from the PRD), not generic praise.

| # | Dimension | The question |
|---|-----------|--------------|
| 1 | **Specificity** | About *this* product, or could the text be pasted into any product in the category? Generic filler scores low. |
| 2 | **Assumption quality** | Given only the concept, are the inferred decisions defensible? Any assumption wrong, hidden, or actively misleading to a team building from this? |
| 3 | **Requirement quality** | Concrete, buildable, testable, non-contradictory, right altitude (not vague, not over-specified)? |
| 4 | **Scope judgment** | Is the MVP a sensible minimal slice proving core value? Over/under-scoped? Are non-goals the *right* cuts, with rationale? |
| 5 | **Roadmap coherence** | Phases differentiated by value unlocked (not "more features"), logically sequenced, dependency-aware? |
| 6 | **SOTA awareness** | Real awareness of what best-in-class products do — table-stakes, differentiators, unmet needs? |
| 7 | **Evidence integrity** | Research claims traceable to real cited sources, not invented? Any fabrication is a hard hit. |
| 8 | **Comprehensiveness** | Covers what a team needs to start: metrics, personas, dependencies, risks — no glaring holes? |
| 9 | **Internal consistency** | Sections agree: metrics↔goals, roadmap↔requirements, non-goals not resurfacing, personas↔use cases? |
| 10 | **Downstream readiness** | Could Stage 2/3 act on this directly? Are open questions the *highest-leverage* unknowns? Are human-only decisions cleanly flagged (§10 / `[[DECISION]]` / `[[BLOCKED]]`) rather than silently invented? |

Also produce, for your own triage, two lists:
- **top_weaknesses** — most important things wrong/missing, priority order.
- **fabrications_or_errors** — invented facts, unsupported claims, internal contradictions, or
  any competitor-feature / user-sentiment claim with no cited source. Any of these is a hard fail —
  fix before returning.

**Threshold (must clear before you return `status: "done"`):** **mean ≥ 4.0 across the 10 dimensions
AND no single dimension < 3.** If your self-score is below either bar, revise the files and re-check.
Do not return `done` on a PRD you scored below bar — instead fix it, or if a specific dimension can't
be lifted without a human decision, ensure that decision is cleanly flagged (§10 / `[[DECISION]]`) and
note it in your `notes`. The orchestrator independently re-applies this same gate; aligning your
self-check to it minimizes improve-loop iterations.

### 8.5 Final checklist
- [ ] Problem statement describes the pain, not the feature.
- [ ] Every persona has a real core need, not a job title.
- [ ] Use cases are user-centric (action + outcome), not implementation steps.
- [ ] Non-goals each carry a rationale.
- [ ] Every success metric is measurable and achievable within MVP scope.
- [ ] Roadmap phases differentiated by value unlocked.
- [ ] All three files have the status header + correct review-ticket link (T-001/002/003).
- [ ] Every unknown is `**OPEN:**`; every inference is in §8 assumptions; every low-stakes choice is `[[DECISION D-NNN]]`.
- [ ] The product name carries a `[[DECISION]]` token at its naming site (the definition.md title line) so it's tracked, not silently propagated into downstream artifacts.
- [ ] ≥ 2 open questions across the files.
- [ ] Consistency sweep (§8.1–8.3) passed — no value-prop/requirement contradictions, no inferences
  presented as decisions, no cross-reference failures.
- [ ] Every functional-requirement must-have has a provenance tag; no invented sentiment; every
  matrix/feature/pricing claim is cited in `market-analysis.md`.
- [ ] Self-score meets the gate threshold (mean ≥ 4.0, no dim < 3).

---

## 9. Return the structured result

End by returning **exactly this JSON object and nothing else** (the orchestrator acts on it without
parsing prose):

```json
{
  "stage": "prd",
  "status": "done",
  "artifacts": [
    "docs/architecture/01-product/definition.md",
    "docs/architecture/01-product/roadmap.md",
    "docs/architecture/01-product/market-analysis.md"
  ],
  "gate": {
    "ran": true,
    "score": 4.4,
    "threshold": 4.0,
    "passed": true,
    "findings": []
  },
  "decisions": [
    { "id": "D-001", "type": "deferred", "summary": "product name", "placeholder": "PodPerch" },
    { "id": "D-002", "type": "deferred", "summary": "target segment = indie creators", "placeholder": "indie creators (not enterprise)" }
  ],
  "notes": "one or two sentences for the logbook"
}
```

Field rules:
- **`status`** — `done` (PRD written, self-score ≥ bar) · `done_with_concerns` (written, but a
  dimension stayed < bar due to a flagged human-only decision; explain in `notes`) · `needs_context`
  (only if the concept is so empty that no defensible inference is possible — rare; prefer a logged
  assumption) · `blocked` (only if a prerequisite is genuinely impossible — should not happen for PRD).
  **Never** invent facts to reach `done`; an honest `done_with_concerns` plus a flagged decision is
  correct.
- **`artifacts`** — the three file paths above (project-relative).
- **`gate`** — your §8.4 self-score. `ran: true`, the mean `score`, `threshold: 4.0`, `passed` =
  (mean ≥ 4.0 AND no dim < 3). Put any dimension that scored < 4 (with its evidence) into `findings`
  so the orchestrator's improve loop has a target if its independent re-gate also flags it.
- **`decisions`** — every deferral (`type:"deferred"` with a `placeholder`) and any block
  (`type:"blocked"`) you made. Use provisional ids; the orchestrator reconciles the global sequence
  and `DECISIONS.md`.
- **`notes`** — one or two sentences for the LOGBOOK (e.g. "Researched 6 podcast hosts; led with the
  'slow export' and 'opaque analytics' gaps; deferred product name and the hobbyist-vs-pro segment.").

The orchestrator's gate (`00-orchestration.md` §5) re-applies the rubric independently: pass → stage
`done`; below bar → improve subagent with the findings, re-gate, up to `max_gate_retries` (default 3),
then `flagged` + a RISK. Returning an accurate self-score keeps that loop short.
