# Stage 4 — Design System, UX Flows & Aesthetic Direction (conditional — UI projects only)

> Distilled from: frontend-design + web-design-guidelines + tailwind-design-system + composition-patterns (+ usability-is-existence, frontend-ux-audit for the gate). Re-sync when: any of those change.

This is the procedure a **fresh subagent** follows for the **Design** stage. It is **conditional**:
it runs only when the project has a real UI surface (web / mobile / desktop). For a CLI, API, or
library with no UI, it does nothing and returns immediately (§1).

It runs **fully autonomously — there is no human to approve a mockup.** That constraint shapes
everything here: the deliverable is **code and specs**, not images. There is no design-review meeting
and no "pick option A or B" prompt — where a designer would present comps and wait, this stage
**commits to one distinctive direction, writes it down, and records reversible aesthetic choices in
the ledger** (`08-decisions-ledger.md`) so a human can re-skin later without a rewrite. It never
stops, never blocks on a human, and never invents a fact it doesn't have.

**Why this stage exists at all — the anti-generic mandate.** An autonomous concept→code pipeline,
left alone, ships the default-Tailwind / generic-AI look: Inter on white, a timid purple-on-white
gradient, evenly-distributed greys, predictable card grids — UI with no point of view. This stage is
the dedicated counter-force. Its entire reason for being is to force a *distinctive, intentional*
visual identity and a *usable, all-states* interaction model **before** any ticket is written, so the
implement stage builds **to** a coherent system instead of improvising a different generic look in
every wave. If the output of this stage could be pasted onto an unrelated product unchanged, the
stage has failed — that is the bar the gate (§7) enforces.

Read `08-decisions-ledger.md` alongside this file (how to defer vs. block) and `00-orchestration.md`
§4/§5/§6 (the result contract and the gate policy).

---

## 0. Inputs and the pre-owned-set rule

By the time this stage runs, stages 1–3 have written and gated a fixed set of artifacts. They are
**inputs**, never outputs of this stage:

| Pre-owned artifact | Owner | This stage's relationship |
|---|---|---|
| `docs/architecture/01-product/definition.md` | 1 (PRD) | the surfaces, personas, use cases, and NFR accessibility row come from here |
| `docs/architecture/01-product/roadmap.md` | 1 (PRD) | scope the design to Phase-1 use cases first |
| `docs/architecture/01-product/market-analysis.md` (if present) | 1 (PRD) | competitor look-and-feel is *anti-reference* fuel (§3) — what to NOT look like |
| `docs/STACK.md` + `docs/architecture/adr/*` | 2 (stack) | the UI stack (framework, CSS engine, component lib) constrains *how* tokens/components are expressed |
| `docs/architecture/**` system/data/surface contracts | 3 (contracts) | surface contracts (`08-admin/`, `09-public-site/`, `10-features/`) name the screens this stage designs flows for |

**THE RULE:** these are **fixed inputs**. Reference and build on them; **never re-draft, edit, or
gap-flag them.** If `03-contracts.md` already drafted a thin `04-design-system/design-tokens.md` stub
(it may, per its Tier-2 menu), this stage is the one that **fills it with real content** — that is not
a violation, it is this stage's job; the design-system folder is **this stage's to own and complete.**
But `01-product/*`, `STACK.md`, and `adr/*` are off-limits. If one looks wrong, that is a one-line
`notes` observation for the orchestrator, not a license to rewrite.

**What this stage owns and produces:** everything under `docs/architecture/04-design-system/`
(aesthetic direction, tokens, component specs, UX flows) — written as **code/specs** in the shared
contract format — plus one review ticket per artifact. It does **not** write application source code
(that is the implement stage) and does **not** produce image mockups.

---

## 1. STEP 1 — UI-surface check (the conditional gate) — DO THIS FIRST

Before any design work, decide whether this stage applies at all.

```
1. Read docs/architecture/01-product/definition.md → its surfaces (§ use cases, functional reqs,
   and any "surfaces" the PRD names: web dashboard / public site / mobile app / desktop app / admin).
2. Read docs/STACK.md → the chosen UI layer (a frontend framework + CSS engine + component lib ⇒ UI;
   a pure server/runtime with no view layer ⇒ no UI).
3. Decide:
   - HAS a UI surface (web / mobile / desktop / any rendered human-facing screen) → proceed to §2.
   - NO UI surface (CLI, REST/GraphQL API, library/SDK, daemon, data pipeline) → SKIP.
```

**If NO UI surface — skip cleanly and return immediately:**

```json
{
  "stage": "design",
  "status": "done",
  "artifacts": [],
  "gate": { "ran": false },
  "decisions": [],
  "notes": "skipped — no UI surface (CLI/API/library per PRD surfaces + STACK.md)"
}
```

Return that and stop. Do **not** create a `04-design-system/` folder, do **not** invent a UI to
justify the stage. A skipped stage is `done` (per `00-orchestration.md` §3), not a new status. The
orchestrator already pre-screens this from the PRD + stack, but **re-confirm here** — you have the
actual files; the orchestrator's pre-screen is a hint, this is the authoritative check.

**Edge cases:**
- **API with a docs/playground site, or a CLI with a marketing landing page** → that landing/docs
  surface *is* a UI; proceed, but scope the design to that surface only (a docs site, not an app).
- **TUI (terminal UI):** treat as UI — it has visual/interaction design (layout, color, key-flows),
  but express the "tokens" as a terminal palette + a keybinding/flow spec, and skip the
  web-specific gate items (contrast-as-WCAG becomes terminal-palette legibility; focus-ring becomes
  selected-row affordance). Note the adaptation in `notes`.
- **Ambiguous** (PRD mentions "an interface" but the stack is headless) → default to the lighter
  reading, record a `[[DECISION D-NNN: design scope = <X>]]`, proceed; never stop to ask.

---

## 2. Procedure (autonomous, no-stop) — for projects WITH a UI

```
2.  AESTHETIC DIRECTION (§3): derive ONE distinctive visual direction from product + audience.
      → write design-brief.md + 0001-aesthetic-direction.md (an ADR-style decision record).
3.  DESIGN SYSTEM (§4): tokens (color, type, spacing, radii, shadow, motion) + component specs,
      AS CODE/specs, expressed in the project's CSS engine.
      → write design-tokens.{ext} + tokens.md + components.md.
4.  UX FLOWS (§5): for each Phase-1 use case, the flow with EVERY state
      (empty / loading / partial / error / success / edge), each with a discoverable entry point.
      → write ux-flows.md.
5.  Format every artifact in the contract shape (§6); file one review ticket per artifact.
6.  SELF-CHECK against the gate rubric (§7.5) before returning; fix in place if below bar.
7.  RETURN the stage-result JSON (§8). The orchestrator then runs the design/UX gate (§7).
```

Drafting runs straight through — no checkpoints, no "show the user a comp." The **gate** (§7),
dispatched by the orchestrator as a separate subagent, is the review.

---

## 3. STEP 2 — Aesthetic direction (the distinctive-not-generic core)

This is the heart of the stage and the lesson of `frontend-design`: **commit to a bold, intentional
conceptual direction** and execute it with precision. Intentionality, not intensity — refined
minimalism and expressive maximalism both pass; *defaultness* fails.

### 3.1 Derive the direction from the product, not from habit

Answer these in `design-brief.md`, each grounded in the PRD (cite the persona/use-case/segment):
- **Purpose & user:** what problem the interface solves and *who* sits at the keyboard (from the PRD
  personas). The audience sets the quality bar: a tool for photographers/designers must be visually
  credible; an internal ops tool must be fast and unambiguous; a finance tool must read as trustworthy.
- **Tone — pick an extreme and name it.** Choose a clear conceptual lane and commit: brutally
  minimal, editorial/magazine, retro-futuristic, organic/natural, luxury/refined, playful/toy-like,
  brutalist/raw, art-deco/geometric, industrial/utilitarian, soft/pastel, technical/monospace, etc.
  Don't average several into mush — pick one and make it *true to this product*.
- **The one memorable thing:** the single element someone remembers — a distinctive type pairing, a
  signature accent + motion, an unusual layout rhythm. Name it explicitly.
- **Anti-references:** from `market-analysis.md`, what the competitors look like — and an explicit
  decision to **not** look like that. This is where "distinctive" gets operationalized: name the
  generic pattern in this category and reject it.

### 3.2 The anti-generic rules (hard constraints, carried from frontend-design)

These are **forbidden by default** in this stage's output; deviating requires a logged
`[[DECISION D-NNN]]` with a real product reason:
- **No default/system font stack as the identity.** Avoid Inter, Roboto, Arial, and bare
  `system-ui` as the *display/brand* face. Pair a distinctive display font with a refined body font.
  (A system stack as a deliberate, named "Swiss-neutral" or "system-native" choice is allowed — but
  then it's an intentional decision, recorded as such, not a fallback.)
- **No cliché palette.** Especially no purple→blue gradient on white as the signature. Commit to a
  cohesive palette with a dominant color and sharp, sparing accents — not timid, evenly-distributed
  greys.
- **No predictable, evenly-spaced card-grid-on-white** as the only layout idea. Consider asymmetry,
  deliberate overlap, a strong type-driven hierarchy, generous negative space *or* controlled density
  — whatever the chosen tone demands.
- **Atmosphere over flat fills** where the tone calls for it: gradient meshes, noise/grain textures,
  geometric motifs, layered transparency, considered shadows — matched to the aesthetic, not bolted on.
- **Never converge.** Do not reach for the same trendy default every run (e.g. always Space Grotesk,
  always the same dark-glassmorphism). The direction must be derived fresh from *this* product.

### 3.3 Record it as a decision (ADR-style)

Write `docs/architecture/04-design-system/0001-aesthetic-direction.md` in the contract format,
capturing: the chosen tone (one named direction), the rationale tied to the audience, the type
pairing, the palette intent, the motion personality, and the anti-references rejected. Because the
exact brand identity (final palette, the actual licensed typeface, logo) is a classic deferrable —
there's no human to ratify branding — mark the *brand-specific* choices as reversible:
`[[DECISION D-NNN: brand palette pending — provisional <name> chosen]]`,
`[[DECISION D-NNN: display typeface pending — provisional <font> chosen]]`. The *system* (that there
IS a dominant color, a display/body split, a motion language) is committed; the *exact values* are
provisional placeholders the human can swap. This is how the stage stays distinctive **and**
overridable. Never block on branding — choose a strong, specific provisional and log it.

---

## 4. STEP 3 — Design system (tokens + components, as code/specs)

Distilled from **tailwind-design-system** (token architecture), **web-design-guidelines** (the
concrete UI rules tokens must satisfy), and **composition-patterns** (how components are structured).
Everything here is written as **code/specs**, not prose description and not images — the code is the
realization, and the implement stage builds against it.

### 4.1 Token architecture — two layers, semantic over raw

The single most important token rule (from tailwind-design-system practice): **never let components
reference raw scale values directly; give every raw value a *semantic* alias and have components use
the semantic layer.** This is what makes a re-skin (or the deferred real brand palette) a one-file
change instead of a find-replace across the app.

```
raw/primitive layer   →   semantic/role layer   →   components consume the semantic layer
  blue-600: #2563eb         color-accent: blue-600     <Button> uses color-accent, never blue-600
  neutral-50: #fafafa       color-surface: neutral-50
  space-4: 1rem             space-inset-md: space-4
```

Express the tokens **in the project's actual CSS engine** (read `STACK.md`):
- **Tailwind** → a `tailwind.config.{ts,js}` `theme.extend` (or a `@theme` block for Tailwind v4) plus
  CSS custom properties on `:root` for the semantic layer, so runtime theming works.
- **Plain CSS / CSS Modules** → CSS custom properties on `:root` (raw) + a semantic `:root` block.
- **CSS-in-JS / RN** → a typed `tokens.ts` exporting the two layers.
- If the stack's CSS engine is genuinely undecided, `**OPEN:**` it and write the tokens as
  framework-neutral CSS custom properties; do not fabricate a config for a tool that wasn't chosen.

Define **all** of these token families (omit one only with a stated reason):

| Family | What to define | Distilled discipline |
|---|---|---|
| **Color** | raw ramp(s) + semantic roles: `surface`, `surface-raised`, `text`, `text-muted`, `accent`, `accent-fg`, `border`, `ring`, `success`/`warning`/`danger` (+ their `-fg`) | every text/background **pair** must meet WCAG AA contrast (§7.4); dark-mode roles if the direction uses dark |
| **Type scale** | a named modular scale (e.g. `xs sm base lg xl 2xl …` with size + line-height + weight + tracking), display vs body family | tabular-nums for numeric columns; `text-wrap: balance`/pretty on headings; the distinctive pairing from §3 |
| **Spacing** | a single consistent scale (e.g. 4px base: `1 2 3 4 6 8 12 16 24`) + semantic insets/stacks | semantic names (`inset-md`, `stack-lg`) so layout reads intent, not magic numbers |
| **Radii** | `none sm md lg full` tuned to the tone (sharp for brutalist, soft for friendly) | one coherent rhythm; not a different radius per component |
| **Shadow / elevation** | an elevation ramp (`0 1 2 3`) matched to the aesthetic (flat → dramatic) | consistent light source; shadows express elevation, not decoration-by-default |
| **Motion** | duration tokens (`fast`/`base`/`slow`), easing tokens, and a stated `prefers-reduced-motion` reduced variant | animate only `transform`/`opacity`; never `transition: all`; interruptible (§7.4) |
| **Layout** | breakpoints, container max-widths, grid/columns, z-index scale | a z-index *scale*, not ad-hoc 9999s |

### 4.2 Component specs — composition over configuration

Distilled from **composition-patterns**. Specify the core component set the Phase-1 surfaces need
(typically: Button, Input/Field, Select, Checkbox/Radio, Card, Dialog/Modal, Toast, Tabs, Menu,
Table/List, Nav, plus product-specific ones). For each, write a **spec** (props/anatomy/states/
variants/tokens-used/a11y), not the implementation. Apply these rules in the spec:

- **Explicit variants, not boolean-prop soup.** Do **not** specify a component customized by stacking
  booleans (`isPrimary`, `isLarge`, `isDanger`, `isLoading` all on one component). Specify a single
  `variant` enum (`primary | secondary | ghost | danger`) and a `size` enum, or distinct named
  variant components. Each boolean doubles the state space and breeds impossible combinations — name
  the variants instead, so the API documents itself and has no impossible states.
- **Compound components for anything with parts.** For composite UI (Dialog, Menu, Tabs, a Field with
  label+control+error+hint, Card with header/body/footer), specify a **compound component with shared
  context** — `Dialog.Root / Trigger / Content / Title / Close`, `Field.Root / Label / Control /
  Error` — where subparts read shared state from context rather than via prop-drilling. Consumers
  compose exactly the parts they need; no hidden conditionals.
- **Children over render-props.** Specify composition via `children`, not `renderHeader` /
  `renderFooter` callback props.
- **State decoupled from presentation.** A provider owns state; presentational subparts consume it.
  This keeps the same visual component reusable across different state sources.
- **Every interactive component lists its states up front:** default, hover, active, focus-visible,
  disabled, loading, and (where it holds data) empty/error. A spec that omits focus-visible or loading
  is incomplete (the gate checks this).
- **If the stack uses an off-the-shelf primitive lib** (shadcn/Radix/Headless UI/MUI), specify the
  **theming + variant layer over it** (which primitives, how tokens map to them, the variant API) —
  not a from-scratch reimplementation. Match what `STACK.md`/contracts already chose.

Write the component specs to `docs/architecture/04-design-system/components.md` (one section per
component). Forward-reference the files that will implement them in the Files table (§6) — those are
the implement stage's to create.

### 4.3 Token file is a real artifact

Write at least one **machine-usable token file** (e.g.
`docs/architecture/04-design-system/tokens.css` or `tokens.ts`, matching the stack) containing the
two-layer tokens — not just a prose table. This is the contract the implement stage imports. The
prose `tokens.md` explains and indexes it; the token file *is* it. (If the eventual app source layout
is known from the contracts, you may instead note the intended source path — e.g.
`src/styles/tokens.css` — in the Files table and keep the canonical copy under the design-system
folder; do not write into app source, that's the implement stage.)

---

## 5. STEP 4 — UX flows (every state, every entry point)

Distilled from **usability-is-existence** and **frontend-ux-audit**. For each **Phase-1 use case**
in the PRD (and each screen named by the surface contracts), specify the interaction flow in
`docs/architecture/04-design-system/ux-flows.md`. This is what stops the implement stage from building
happy-path-only screens.

### 5.1 The usability invariant (non-negotiable)

From `usability-is-existence`: **a feature does not exist unless a first-time user can discover and
use it without prior knowledge.** Therefore every flow MUST begin from a **visible, discoverable entry
point** in the UI — never "navigate to `/secret-route`", never "call the API directly", never "the
user already knows it's there." If a use case has no discoverable entry point, that is a design defect
to fix here, not defer. State the entry point explicitly for every flow.

### 5.2 Specify every state (the all-states rule)

For each flow, the source skills converge on the same failure mode: shipping only the success path.
Specify, for each step that touches data or async work, **all** of these states — each with what the
user sees and the token/component that renders it:

| State | What to specify |
|---|---|
| **Empty / first-run** | the zero-data view: a clear explanation of what this is for + a single prominent, specifically-labeled CTA that starts the creation flow ("Create your first project", not "Add"). A dead-end empty state is a HIGH defect. |
| **Loading** | the pending affordance (skeleton/spinner), label ends with `…` ("Saving…"); the action's control stays usable until the request starts, then shows progress. |
| **Partial / streaming** | if data arrives incrementally, what renders meanwhile. |
| **Error** | inline, next to the cause; the message includes the **fix / next step**, not just the problem; on form submit, focus moves to the first error. Recovery path stated. |
| **Success** | the confirmation (toast/inline/state change), announced to assistive tech (`aria-live`). For destructive actions: a confirmation step or an undo window — never immediate-and-silent. |
| **Edge** | long content (truncation/wrap), zero/one/many counts, very long user input, offline/permission-denied, slow network. |

### 5.3 Flow spec shape (per use case)

```
### Flow: <use-case name from PRD §4.x>
- Persona: <who> · Entry point: <the visible UI element they start from>
- Goal: <what they achieve>
- Steps: 1) sees … 2) does … 3) system responds … (each step names the component + tokens)
- States: empty / loading / partial / error / success / edge — each specified per §5.2
- Time-to-value: <step count to first meaningful result; flag if > 5>
- Discoverability: entry point is High/Medium — never Low/None (fix if Low)
- Progressive disclosure: advanced options hidden behind a clear affordance, not all-at-once
- A11y notes: keyboard path, focus order, the announced states
```

Keep flows user-centric (action + outcome), not implementation steps. Cover the Phase-1 use cases
fully; later-phase flows can be sketched or left as `**OPEN:**`.

---

## 6. Output format (contract shape, matches the architecture tree)

Every artifact this stage writes uses the **same contract template** the rest of `docs/architecture/`
uses (`one-shot/assets/templates/contract-template.md`): status header → one/two-paragraph intro →
numbered sections → Files table → Open questions. So the design-system folder reads as one uniform set
with the system/data contracts.

**Artifacts (all under `docs/architecture/04-design-system/`):**

| File | What it is |
|---|---|
| `design-brief.md` | the §3.1 brief: purpose, audience, tone, the one memorable thing, anti-references |
| `0001-aesthetic-direction.md` | the §3.3 ADR-style decision record for the committed direction (provisional brand values tokenized) |
| `tokens.md` | prose index/explanation of the token system (§4.1) — points at the token file |
| `tokens.css` *(or `tokens.ts`, per stack)* | the **real** two-layer token file the implement stage imports (§4.3) |
| `components.md` | component specs (§4.2): anatomy, variants, states, tokens-used, a11y, per component |
| `ux-flows.md` | the §5 flows with all states + discoverable entry points |

Collapse to fewer files for a tiny surface (e.g. fold `tokens.md` into `design-brief.md`) — but the
**token file**, the **component specs**, and the **flows** must each exist as real content.

**Status header on every file:**
`> **Status:** ⚠ Draft — Unreviewed  ·  **Review ticket:** [T-NNN](../../TICKETS.md)`
Nothing here is ever `✅ Live` — no human ratified it (mirrors `04-contracts-audit.md` §1). Ratification
later flips the status.

**Style rules (same as the rest of the tree):** imperative present tense; no "we"/"the team"/"the
designer" as actors; no marketing voice (this is an internal contract, not a brochure); define jargon
inline on first use; numbered top-level sections; tables for token sets / variant matrices / state
tables; fenced code blocks with language tags for token files and component-anatomy snippets;
cross-references as relative-path markdown links.

**Open-questions discipline:** every artifact has ≥1 real open question with a resolution trigger
(e.g. "Final brand palette — provisional `Ember` chosen; ratify or replace `[[DECISION D-007]]` once
branding exists"). An empty open-questions section means something was invented. Never fabricate a
token value or a flow you don't have a basis for — `**OPEN:**` it.

**File the review tickets.** Append one ticket per artifact to `docs/TICKETS.md` (format per
`assets/templates/TICKETS.md`) and back-reference it from each Status header:

```
### T-NNN — Review and ratify <design-system artifact>
- **Status:** open
- **Area:** docs / architecture / 04-design-system
- **Depends on:** none
- **Source contract:** docs/architecture/04-design-system/<file>
- **Description:** Review the autonomously-drafted <name>; ratify (flip Status header to ✅) or revise.
  Ratify the provisional brand decisions (grep `[[DECISION`) — palette, typeface, etc.
```

Allocate `T-NNN` sequentially within TICKETS.md (the stage owns `T-` ids directly; the orchestrator
owns the `D-/B-/R-` ledger ids — propose decisions in the result, it numbers them).

---

## 7. THE GATE — design / UX review

This is the gate the **orchestrator dispatches as a separate subagent** after this stage returns
(`00-orchestration.md` §6: *"design/UX review · distinctive, usable, accessible, consistent"*). It is
**not a human review** — it reads the artifacts (and, if the implement stage has produced rendered UI,
may screenshot it, but at this design stage there is usually only specs), emits a structured findings
list, and that list feeds the improve loop. No pausing; review, score, return. Distilled from
**web-design-guidelines** + **frontend-ux-audit** + **usability-is-existence**.

The gate judges **four dimensions**. Each finding names which one it failed.

### 7.1 Distinctive (not generic) — the reason this stage exists
- **Boilerplate test (the decisive one):** could this design system / aesthetic-direction be pasted
  onto an unrelated product in a different category unchanged? If yes → **HIGH** finding
  (`dimension: distinctive`): the direction is generic, the stage failed its mandate.
- Is the §3 direction a *committed, named* tone tied to the audience — or vague ("clean, modern")?
  Vague is a finding.
- Do the tokens violate the §3.2 anti-generic rules without a logged `[[DECISION]]` reason? (Inter/
  system as the brand face, purple-on-white gradient signature, radius/shadow with no coherent rhythm,
  the same trendy default every run.) Each is a finding.

### 7.2 Usable (clear flows, all states)
- Does **every** Phase-1 use case have a flow with a **discoverable entry point** (usability-is-
  existence)? A flow reachable only by direct URL / prior knowledge → **HIGH** (`dimension: usable`).
- Does every data/async step specify **all** states (empty/loading/error/success/edge, §5.2)? A
  missing **empty-state CTA** or a **missing error/loading** state is a finding (HIGH for a primary
  flow). A dead-end empty state is HIGH.
- Time-to-value > 5 steps, or value gated behind heavy configuration, with no progressive disclosure?
  Finding.
- Destructive actions without a confirm/undo affordance? Finding.

### 7.3 Accessible (WCAG AA basics, design-time)
The design-time subset of `web-design-guidelines` — judging the *spec*, not running an audit tool:
- **Contrast:** does every semantic text/background **pair** in the token set meet WCAG AA (**4.5:1**
  normal text, **3:1** large text and UI/icon boundaries)? A token pair that fails is a finding
  (HIGH if it's body text). State the computed ratio for the primary pairs in `tokens.md`.
- **Focus:** does every interactive component spec a **visible focus-visible** state (never
  `outline:none` with no replacement)?
- **Semantics:** do specs use the right element (button for actions, link for navigation — not
  `div`+onClick)? Are icon-only controls given an accessible label? Decorative icons hidden from AT?
- **Keyboard:** is every flow operable by keyboard, with a sensible focus order, and are async state
  changes announced (`aria-live`)?
- **Forms:** label (or `aria-label`) on every control; error shown inline + focus moved to first
  error; semantic input types/`inputmode`; labels share the control's hit target.
- **Motion:** does the motion token set include a `prefers-reduced-motion` reduced/disabled variant,
  animate only `transform`/`opacity`, and avoid `transition: all`?
- **Images/CLS, i18n:** explicit image dimensions specified; dates/numbers via `Intl.*` not hardcoded
  (note categorically — full enforcement is the implement stage's, but the spec must not preclude it).

### 7.4 Internally consistent (uses its own system)
- Do the component specs reference the **semantic tokens** (§4.1) — never raw hex / magic numbers /
  raw scale values inline? A component spec that hardcodes `#2563eb` or `16px` instead of
  `color-accent` / `space-inset-md` is a finding (the two-layer rule is broken).
- Is there **one** type scale, **one** spacing scale, **one** radius rhythm, **one** elevation ramp —
  not divergent ad-hoc values per component?
- Do the components avoid boolean-prop proliferation (explicit `variant`/`size` enums; compound
  components for composite UI) per §4.2? A boolean-soup component API is a finding.
- Do tokens/flows contradict a **pre-owned input** (the PRD's accessibility NFR, a surface named in
  the contracts that has no flow, the stack's CSS engine)? Cross-check; attribute the finding to the
  design artifact, never to the pre-owned file.

### 7.5 Self-check before returning (align to the gate)
Before returning `status: "done"`, self-apply §7.1–§7.4 and fix in place. The cheapest pass is the one
that never bounces off the gate. In particular, before returning, verify: the boilerplate test passes
(distinctive); every Phase-1 flow has an entry point + all states (usable); every primary token pair's
contrast is computed and ≥ AA (accessible); every component spec uses semantic tokens only
(consistent). Put any item you couldn't fully resolve (e.g. a contrast pair pending the real brand
color) into your result `gate.findings` with its dimension, so the orchestrator's independent re-gate
has a target and the improve loop is short.

### 7.6 Findings format + threshold

Each finding is one object (same shape as `04-contracts-audit.md`):

```json
{
  "id": "F-001",
  "artifact": "docs/architecture/04-design-system/components.md",
  "dimension": "consistent",
  "severity": "high",
  "issue": "Button spec hardcodes #2563eb and 16px instead of color-accent / space-inset-md (two-layer token rule broken).",
  "fix_hint": "Replace inline values with the semantic tokens defined in tokens.css; add a `variant` enum instead of isPrimary/isDanger booleans."
}
```

- **`dimension`** ∈ {`distinctive`, `usable`, `accessible`, `consistent`}.
- **`severity`** — `high | medium | low`, assigned by what a downstream implementer would get wrong:
  - **HIGH** — generic/boilerplate direction; a primary flow with no discoverable entry point; a
    missing empty/error/loading state on a primary flow; a body-text contrast pair below AA; no
    focus-visible on interactive components; components ignoring the token system.
  - **MEDIUM** — a non-primary flow missing one state; a large-text contrast pair below 3:1; a
    boolean-prop component that should be variants; a vague (not committed) tone.
  - **LOW** — hygiene: a single radius outlier, a missing `…` on a loading label, an open question not
    phrased with a trigger.
  When unsure between two levels, articulate the bad outcome; if you can't, pick the lower level
  (mirrors the audit rule — don't inflate severity to force a gate failure).

**Threshold (per `00-orchestration.md` §6): no HIGH-severity findings.** `passed` is `true` **iff**
`counts.high == 0`. Medium/low are reported (so the improve loop can clear them and they surface in the
final report) but do not fail the stage. On a HIGH miss, the orchestrator dispatches an improve
subagent with the findings, re-gates, up to `budget.max_gate_retries` (default 3); still failing →
the stage is `flagged`, a RISK (`R-NNN`) is logged to `DECISIONS.md`, and the pipeline continues. The
findings feed the **improve loop**; the gate never edits the artifacts itself.

**Gate output (slots into the stage-result `gate` block):**

```json
{
  "ran": true,
  "audited": ["docs/architecture/04-design-system/design-brief.md", "..."],
  "threshold": "no high-severity findings",
  "counts": { "high": 0, "medium": 1, "low": 2 },
  "passed": true,
  "findings": [ { "id": "F-001", "artifact": "...", "dimension": "consistent", "severity": "medium", "issue": "...", "fix_hint": "..." } ]
}
```

---

## 8. Stage-result contract (what this subagent returns)

End by returning **exactly this JSON object and nothing else** (per `00-orchestration.md` §4). The
orchestrator reconciles `DECISIONS.md` ids, records artifacts, then dispatches the gate (§7).

```json
{
  "stage": "design",
  "status": "done",
  "artifacts": [
    "docs/architecture/04-design-system/design-brief.md",
    "docs/architecture/04-design-system/0001-aesthetic-direction.md",
    "docs/architecture/04-design-system/tokens.md",
    "docs/architecture/04-design-system/tokens.css",
    "docs/architecture/04-design-system/components.md",
    "docs/architecture/04-design-system/ux-flows.md"
  ],
  "gate": { "ran": false },
  "decisions": [
    { "id": "D-NNN", "type": "deferred", "summary": "brand palette pending — provisional 'Ember' chosen", "placeholder": "Ember (warm terracotta accent on near-black)" },
    { "id": "D-NNN", "type": "deferred", "summary": "display typeface pending", "placeholder": "Fraunces (display) + Public Sans (body)" }
  ],
  "notes": "one or two sentences for the logbook"
}
```

Field rules:
- **`status`** —
  - `done` — UI project: artifacts written, review tickets filed, self-check ≥ bar.
    **Also** the no-UI skip case (§1), with `artifacts: []` and `notes` explaining the skip.
  - `done_with_concerns` — written, but a dimension stayed below bar due to a flagged deferrable
    (e.g. real contrast can't be confirmed until the brand palette is ratified); explain in `notes`.
  - `needs_context` — only if a pre-owned input needed to design (e.g. the surface contracts) is
    actually missing/empty; the orchestrator supplies it and re-dispatches.
  - `blocked` — only on a genuinely fatal condition (a required pre-owned artifact absent — really a
    stage-1/2/3 failure to surface). Designing a UI almost never blocks: choose provisional values and
    log them instead of stopping.
  **Never** invent a token/flow to reach `done`; an honest `done_with_concerns` + a flagged
  `[[DECISION]]` is correct.
- **`gate.ran` = false** — this stage does not self-gate; the design/UX review runs as a separate
  dispatch (§7). (The §7.5 self-check is internal hygiene, not the gate.)
- **`decisions`** — every `[[DECISION]]` (deferrable aesthetic/scoping choice, with a `placeholder`)
  and any `[[BLOCKED]]` you made, using *proposed* ids; the orchestrator assigns the global id and
  writes `DECISIONS.md`. Reversible aesthetic choices (palette, typeface, exact spacing rhythm)
  → `deferred`. This stage essentially never needs `blocked` (designing doesn't require a credential),
  but the path exists (e.g. a paid icon/font license required to even specify the system).
- **`artifacts`** — every file written (design-system files + the touched `docs/TICKETS.md`),
  repo-relative. Never list a pre-owned file. For the skip case, `[]`.
- **`notes`** — one or two sentences for the LOGBOOK (e.g. "Committed an editorial/high-contrast
  direction (Fraunces + Public Sans, terracotta accent); specified 11 components as compound + variant
  APIs; flows cover all 4 Phase-1 use cases with full empty/loading/error states; deferred final brand
  palette + typeface.").

---

## 9. Anti-patterns (autonomous-run failure modes for this stage)

- ❌ **Shipping a generic/default look.** Inter-on-white, purple→blue gradient, boilerplate card grid
  with no point of view. This is the *one thing this stage exists to prevent* — the gate's boilerplate
  test makes it a HIGH finding.
- ❌ **Producing image mockups instead of code/specs.** There is no human to approve comps; the
  deliverable is tokens + component specs + flows. The code is the realization.
- ❌ **Stopping to ask the user to pick a direction or ratify branding.** Commit to one direction,
  choose provisional brand values, log them as `[[DECISION]]`, keep going.
- ❌ **Components referencing raw values** (`#hex`, `16px`, raw scale) instead of semantic tokens —
  breaks the two-layer rule and the consistency dimension.
- ❌ **Boolean-prop soup** (`isPrimary isLarge isDanger isLoading` on one component) instead of
  explicit `variant`/`size` enums and compound components.
- ❌ **Happy-path-only flows** — specifying success but omitting empty/loading/error/edge states.
- ❌ **A feature with no discoverable entry point** (reachable only by direct URL / prior knowledge) —
  by the usability invariant it does not exist; that's a design defect to fix, not defer.
- ❌ **Contrast not checked** — token pairs that fail WCAG AA, or AA never computed for the primary
  pairs.
- ❌ **Re-drafting / editing / gap-flagging a pre-owned file** (`01-product/*`, `STACK.md`, `adr/*`).
  Reference, never touch. (Filling a thin `04-design-system/` stub from stage 3 is *not* a violation —
  this folder is this stage's to own.)
- ❌ **Marking any artifact `✅ Live`** — nothing here is human-approved.
- ❌ **Forgetting a review ticket** per artifact, or **allocating `D-/B-/R-` ids locally** (propose;
  the orchestrator numbers them — only `T-` ids are the stage's).
- ❌ **Running the stage at all for a no-UI project** — the §1 check returns `done` /
  `notes: "skipped — no UI surface"` with no artifacts.

---

## 10. Done criteria

For a **UI project**, the stage is done when the repo has, under
`docs/architecture/04-design-system/`:

1. **`design-brief.md`** + **`0001-aesthetic-direction.md`** — one committed, distinctive, audience-
   derived direction; brand-specific values tokenized as reversible `[[DECISION]]`s.
2. **A real token file** (`tokens.css`/`tokens.ts`, per stack) with the two-layer (raw → semantic)
   system covering color, type, spacing, radii, shadow, motion, layout — plus **`tokens.md`** indexing
   it, with the primary contrast ratios computed.
3. **`components.md`** — the Phase-1 component set specified as variant + compound-component APIs, each
   listing all interactive states and the tokens it uses.
4. **`ux-flows.md`** — every Phase-1 use case as a flow with a discoverable entry point and all states
   (empty/loading/error/success/edge).
5. Every artifact in the shared contract format with a Status header → a review ticket; one
   `Review and ratify` ticket per artifact in `docs/TICKETS.md`.
6. Every reversible aesthetic choice logged as `[[DECISION]]` (proposed in the result), every unknown
   left `**OPEN:**`; nothing fabricated.
7. The pre-owned set untouched and cross-linked.
8. The §7.5 self-check passed and the stage-result JSON (§8) returned, so the orchestrator can run the
   design/UX gate.

For a **non-UI project**, the stage is done the moment §1 returns `status: "done"`,
`notes: "skipped — no UI surface"`, no artifacts.

A future session (and the implement stage) reading `docs/architecture/04-design-system/` should know
the product's visual identity, have a token file to import, have every component's API + states
specified, and know every Phase-1 flow with all its states — so the UI is built **to** a coherent,
distinctive system, not improvised generically wave by wave.
