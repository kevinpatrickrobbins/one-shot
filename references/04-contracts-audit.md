# Contracts Audit + Security-Design Review

> Distilled from: the contracts-audit skill. Re-sync when: contracts-audit changes.

This is the gate that scores the architecture contracts that stage 3 produces. It is **not a human
review** — it runs in a subagent, emits a structured findings list, and that list feeds the
orchestrator's improve loop (`00-orchestration.md` §5). No pausing, no asking; audit, score, return.

The audit runs at **two points**, and both use this same procedure with a **scope** parameter:

- **(a) Stage 3 gate — `scope = all-contracts`.** After `kickstart` (stage 3) writes the contract
  tree, audit *every* contract it owns. This is the hard gate on the architecture before any code is
  written. **Threshold: zero HIGH-severity findings.**
- **(b) Wave-scoped — `scope = named-contracts`.** `06-coding-run.md` invokes this during each
  implementation wave, scoped to the handful of contracts that wave touched, as part of the
  light continuous review. Same checks, same findings format — only the file set narrows. The
  wave's remediation step consumes the findings; the run does not block on them the way the
  stage-3 gate does (see §7).

**What is in scope vs. pre-owned.** The `contracts` stage owns `02-system`, `03-data`, design,
surface, compliance/security, and observability contracts, plus the operational substrate
(`AGENTS.md`, `CLAUDE.md`, `TICKETS.md`, `LOGBOOK.md`). It does **not** own `docs/architecture/
01-product/*`, `docs/STACK.md`, or `docs/architecture/adr/*` — those are **pre-owned** by stages 1–2
(`00-orchestration.md` §6). When `scope = all-contracts`, audit only the stage-3-owned contracts;
treat the pre-owned artifacts as **fixed inputs you cross-check against**, never as audit targets.
You may flag that a stage-3 contract *contradicts* `STACK.md` or `01-product/*` (that is a real
fact-drift finding, attributed to the contract), but never flag the pre-owned file itself as a gap.

When `scope = named-contracts`, audit exactly the contracts named in the invocation; cross-checks
against their siblings are still fair game (a touched contract that now disagrees with an untouched
one is a finding), but do not expand the audited set beyond what was named.

---

## How to run

1. **Resolve scope to a file set.** `all-contracts` → every stage-3-owned contract under
   `docs/architecture/**` plus the substrate files. `named-contracts` → exactly the listed paths.
2. **Read the pre-owned inputs once** (`01-product/*`, `STACK.md`, `adr/*`) so cross-contract
   fact-drift and security-modeling checks have ground truth. Do not audit them.
3. **Walk the failure-mode checklist (§1–§13)** against every in-scope contract. For each hit, emit a
   finding (§ "Findings format"). Do the actual search — open the files, read the tables, resolve the
   paths. Do not assume "they probably got this right."
4. **Run the security-design review (§S)** against `security.md` and any contract that defines a trust
   boundary, a tenant model, an auth flow, or sensitive-data handling.
5. **Score and return** the findings list as JSON (§ "Output"). Do **not** edit the contracts — this
   is a gate; fixing is the improve loop's job. (The standalone skill says "flag before you fix"; here
   the auditor never fixes at all — it only reports.)

---

## The failure modes to check

Distilled from the contracts-audit skill. Every item is a yes/no probe; a "wrong" answer is a finding.

### 1. Status & index integrity
- Does each contract's status header (`✅ Live`, `⚠ Unreviewed`, `🔴 Stub`) match its README / index
  status-table entry? A mismatch is **status drift**.
- Is anything marked `✅ Live` that was never ratified by the human owner — i.e. a one-shot/AI session
  marked its own output Live? In this pipeline **no contract may be `✅ Live`**: nothing here is
  human-approved. A self-promoted "Live" status is itself a HIGH finding (it lies about provenance).
- If a Live contract was corrected, was its locked date updated? (Applies only if a genuinely
  human-locked contract is present as an input.)

### 2. AI-invented / unsupported decisions
- Are specific values (prices, tier names, trial lengths, feature flags, plan IDs, retention windows)
  stated as **decided facts** when neither the PRD, STACK.md, nor a `[[DECISION D-NNN]]` token backs
  them? An invented fact presented as settled is a finding.
- Are "illustrative" / "TBD" disclaimers placed **above** the data they qualify, not below? (Readers
  scan top-down; a disclaimer under a table is missed.)
- Does any section describe a feature, tier, or flow that was never decided (a Free tier, a
  marketplace, a team-approval chain) and isn't traceable to the PRD?
- **one-shot rule:** an undecided value must either be marked open *or* carry a `[[DECISION D-NNN]]`
  placeholder token (see `08-decisions-ledger.md`). A plausible guess with no token and no open-flag
  is an invented decision — flag it and name the missing token.

### 3. Cross-contract fact drift
- Is the same fact stated **consistently** everywhere it appears (a retention window, a state name, a
  table name, a file path, an entitlement key)? `Contract A: "30 days"` vs `Contract B: "6 months"` →
  one is stale; flag **both** locations in one finding.
- Does a lifecycle defined in one contract have its routing/access consequences specified in the
  companion contract (e.g. a `data` lifecycle state with no matching access rule in `security`)?
- Does any stage-3 contract contradict a **pre-owned input** — a stack choice in `STACK.md`, a
  requirement in `01-product/*`, a locked choice in an ADR? Attribute the finding to the contract.

### 4. Stale content from removed / changed features
- Do state-transition tables reference states, tiers, or flows that no longer exist?
- Do code samples return types or import symbols from a superseded model?
- Do seed files, example objects, or entitlement lists include keys for a removed tier/feature?
- Do "forbidden-patterns" tables forbid something the contract itself does elsewhere?
- *Canonical example:* after a Free tier is dropped, contracts still say "downgrade to Free on
  cancellation," still return `'free'` from a state function, or still ship Free-tier seeds.

### 5. Contradictions within a single contract
- Do two sections of the same contract describe the same thing differently? (§3 says "local mirror";
  §10 says "live API calls" for the same data.)
- Does the forbidden-patterns section list an anti-pattern the contract's **own** code samples
  demonstrate?

### 6. Missing state specifications
- Does **every** state in a state machine have a routing/access spec — what routes are reachable,
  what is blocked, what the UI shows in that state?
- Is every state returned by an `effectiveOrgState` / equivalent function also present in the
  canonical states table?
- *Rule:* a state needs **two** kinds of coverage — **type coverage** (it exists in the type system)
  *and* **behavior coverage** (what happens when you're in it). Type-only is a finding.

### 7. File-path correctness
- Do all file paths in the contract resolve to actual locations in the target repo's structure?
- Have generic `{product}` / `{name}` placeholders been resolved to real paths where the product is
  known? (In one-shot the product name may itself be a deferred placeholder — a `[[DECISION D-NNN]]`
  token in a path is acceptable; an *un-tokenised* generic placeholder is a finding.)
- Have directory names been updated after any rename implied by STACK.md or an ADR?

### 8. Business-policy gaps (omission-as-decision)
- Are important **negative** rules stated explicitly rather than left implied?
  - "Tenants can export data without re-subscribing"
  - "There is no Free tier"
  - "Asset IDs are immutable; never reused"
  - "Attribution link does **not** use `rel=nofollow`"
- When something intentionally does **not** exist, does the contract say so? A future implementer
  cannot infer a decision made by silence. "There is no X" and "X is not gated by Y" are as
  load-bearing as positive specs. A missing negative rule on a consequential policy is a finding.

### 9. Missing UI-surface specs
- Is every platform/admin UI mentioned in prose ("Plans UI", "danger zone") also written up as a
  proper spec — fields, actors, access rules?
- Does every system state (restricted, expired, pending_deletion, …) have its admin routing rules
  documented?

### 10. Module / entitlement naming
- Are entitlement keys named after **modules or capability flags**, not products?
  - ✅ `announcement-server-module`, `customDomains`, `aiAltText`
  - ❌ `atlas-module`, `profolio-module`
- Does any module spec assume or hardcode a single product context?

### 11. Numeric values — data-driven vs hardcoded
- Are tier numerics (page caps, storage, rate limits, minutes) referenced as `Plan.limits`-style
  config keys rather than baked as fixed numbers in the contract?
- If a contract says "these values are set via the Plans UI / config," are those values tagged
  **illustrative** consistently in every other contract that repeats them?

### 12. Code-sample correctness
- Do TypeScript snippets use types consistent with the current model (return types, union members)?
- Do `import` statements reference current package names (no renamed/removed packages)?
- Do SQL snippets reference current table names?
- Do snippets contradict the stack in `STACK.md` (a Postgres snippet when the stack is D1, etc.)?

### 13. Link / SEO policy (when the product has public content)
- Do outbound links from generated content use `rel="nofollow"` where link equity should **not** pass,
  and omit it where it should?
- Is the attribution-link policy stated explicitly (pass equity vs suppress)?
- *Skip cleanly* if the product has no public-content/SEO surface — record nothing rather than forcing
  a finding.

---

## §S. Security-design review (one-shot addition)

The checklist above audits *contract hygiene*. This section audits whether the **security contract
actually models the threats this specific product faces** — or is generic boilerplate that would read
the same for any app. This is a **design-time** review: there is no code yet, so you are judging the
*specification*, not an implementation. It is the lighter, design-time complement to the code-level
security audit that runs later at stage 6; here the question is always "does the contract *say* how
this threat is handled," not "is the code correct."

Derive the product's real threat profile from the PRD (`01-product/*`) and the stack (`STACK.md`),
then check that `security.md` (and any contract defining trust boundaries, tenancy, auth, or data
handling) addresses each applicable area. A boilerplate `security.md` that names OWASP categories but
never mentions *this* product's tenants, roles, or sensitive data is itself a HIGH finding.

**S1. Threat model is product-specific, not generic.**
- Does `security.md` enumerate **this** product's trust boundaries (the surfaces from STACK.md: HTTP
  routes, server actions, webhook receivers, queue consumers, cron jobs, third-party callbacks)?
- Is there a stated authentication model (how identity is established) appropriate to the product
  type — not just "we will authenticate users"?

**S2. Authorization is specified, not assumed.** (The most-missed category.)
- For resources owned by a user/tenant, does the contract state that access is checked
  **server-side against the caller's identity** — not merely filtered in the UI?
- Are privileged/admin capabilities defined with an explicit gate, and is the role/permission model
  named (RBAC roles, scopes, capability flags)?

**S3. Tenant isolation — only if the product is multi-tenant.**
- If the PRD describes multiple tenants/orgs/workspaces, does the contract make `tenantId` (or
  equivalent) a **server-enforced** boundary on every data path, including async workers and exports?
- Does it state what happens to data on tenant lifecycle events (suspend, delete) and forbid
  cross-tenant leakage explicitly?
- If the product is **single-tenant**, the contract should say so (a negative rule per §8) — and this
  sub-check is then satisfied, not a finding.

**S4. Secrets & credentials handling is designed.**
- Does the contract state that secrets live in env/secret-store, never in source, and that no secret
  reaches the client bundle (no secret behind a `NEXT_PUBLIC_*` / `VITE_*` / `EXPO_PUBLIC_*` prefix)?
- Are externally-reachable, money-spending, or credentialed actions routed through the
  **blocked-queue** discipline (`08-decisions-ledger.md`) rather than specified as something the
  pipeline performs? A contract that bakes in a real key, or specifies "deploy with these creds," is a
  finding (and should be a `[[BLOCKED B-NNN]]`).

**S5. Data exposure & sensitive-data classification.**
- Does the contract classify sensitive data (PII, credentials, payment data) and state how it is
  protected at rest / in transit, and kept out of logs and error responses?
- Are public vs private data surfaces delineated, so nothing sensitive is implied to be public by
  omission?

**S6. Abuse & input-trust surfaces (design-level).**
- For unauthenticated or high-value endpoints (login, signup, password reset, public APIs, webhooks),
  does the contract call for rate limiting / abuse protection and for **webhook signature
  verification** where third-party callbacks exist?
- Does the contract specify that untrusted input is validated server-side at each trust boundary
  (injection / XSS / path-traversal classes named at least categorically)?

**S7. Compliance-driven security obligations.**
- If the PRD implies a regulated domain (health, payments, children, EU personal data, etc.), does the
  security/compliance contract name the obligation and the control that satisfies it — or is it
  silent? Silence on an implied obligation is a finding (severity scales with the regime).

**Boilerplate test (apply to the whole of §S):** could this exact `security.md` be pasted into an
unrelated product unchanged? If yes, it is generic — raise a HIGH finding
`contract: security.md, issue: "threat model is generic; does not model THIS product's
boundaries/tenancy/data"`.

**Scope note.** Under `scope = named-contracts`, run §S only when one of the named contracts is
`security.md` or otherwise defines a boundary/tenancy/auth/data-handling concern; otherwise skip it.

---

## Findings format

Every finding — failure-mode or security-design — is one object of this exact shape:

```json
{
  "id": "F-001",
  "contract": "docs/architecture/03-data/data-lifecycle.md",
  "severity": "high",
  "issue": "Retention stated as 30 days here but 6 months in security.md (cross-contract fact drift).",
  "fix_hint": "Reconcile to one value across both files in the same pass; cite the PRD or a D-NNN token as the source of truth."
}
```

- **`id`** — `F-NNN`, unique within this audit run. (These are auditor-local; they are distinct from
  the orchestrator's global `D-/B-/R-` ledger ids.)
- **`contract`** — the repo-relative path of the offending contract. For a cross-contract drift,
  name the primary file in `contract` and reference the sibling inside `issue`.
- **`severity`** — `high` | `medium` | `low` (see scoring below).
- **`issue`** — one sentence: what is wrong and which failure mode (§n or §Sn) it is.
- **`fix_hint`** — one actionable sentence the improve subagent can apply directly. Name the file(s)
  to touch and the source of truth to reconcile against. **Never** instruct the auditor itself to fix.

### Severity scoring

Assign severity by **what a downstream implementer would get wrong** if the finding shipped:

- **HIGH** — would cause incorrect or unsafe code, or misrepresents provenance. Examples: an
  AI-invented decision presented as fact with no token; cross-contract fact drift on a
  security/data-lifecycle value; a missing or generic security threat model (any §S HIGH); a contract
  self-marked `✅ Live`; a real secret or "deploy with creds" baked into a contract; an undecided
  consequential policy left to silent omission.
- **MEDIUM** — real defect, lower blast radius: a state with type coverage but no behavior/routing
  spec; a UI surface named in prose but unspecified; a stale code sample; a within-contract
  contradiction that a careful reader could resolve.
- **LOW** — hygiene: a disclaimer placed below its table, a product-named entitlement key, a single
  unresolved generic path placeholder, an illustrative value not tagged everywhere.

When unsure between two levels, state the consequence in `issue` and pick the **lower** level unless a
concrete unsafe/incorrect outcome is articulable — mirroring the codebase-audit rule "if you can't
construct the bad outcome, drop a level." Do not inflate severity to force a gate failure.

**Provenance findings are the exception — always HIGH.** An invented decision/fact presented as
settled with no `[[DECISION]]` token (e.g. an untokenised product name) is **HIGH regardless of
apparent blast radius**, because it misleads every downstream stage; the "drop a level if you can't
construct the bad outcome" rule does **not** apply to provenance findings.

---

## Output

Return **exactly** this JSON and nothing else (it slots into the stage-result contract's `gate` block,
`00-orchestration.md` §4):

```json
{
  "ran": true,
  "scope": "all-contracts",
  "audited": ["docs/architecture/02-system/...", "..."],
  "threshold": "zero high-severity findings",
  "counts": { "high": 0, "medium": 2, "low": 3 },
  "passed": true,
  "findings": [
    { "id": "F-001", "contract": "...", "severity": "medium", "issue": "...", "fix_hint": "..." }
  ]
}
```

- **`passed`** is `true` **iff `counts.high == 0`.** Medium and low findings do **not** fail the
  stage-3 gate — they are still reported so the improve loop can opportunistically clear them and so
  they surface in the final report.
- **`audited`** lists exactly the files examined, so the orchestrator can confirm the scope resolved
  as intended.

---

## How the improve loop consumes findings (gate behavior)

Per `00-orchestration.md` §5:

1. The orchestrator reads `findings`. If `passed` (zero HIGH), the `contracts` stage is marked
   `done` — medium/low findings are carried forward but do not block.
2. If **not** `passed`, the orchestrator dispatches an **improve subagent** with the HIGH findings
   (and, cheaply, the mediums). That subagent edits the named contracts using each `fix_hint`,
   honoring the contracts-audit discipline: **fix cross-contract facts in the same pass** (never
   patch one file and defer its sibling), keep illustrative disclaimers above their tables, and add a
   `[[DECISION D-NNN]]` token (not a guess) wherever a value is genuinely undecided.
3. The orchestrator **re-runs this audit** (same scope). Repeat up to `budget.max_gate_retries`
   (default 3).
4. Still ≥1 HIGH after the budget → the stage is marked **`flagged`**, a RISK (`R-NNN`) is appended to
   `DECISIONS.md` → Risks summarizing the unresolved HIGH findings, and the pipeline **continues**.
   The only hard stop is a fatal/`blocked` condition (a prerequisite artifact missing), never a
   contracts finding.

**Wave-scoped behavior (`scope = named-contracts`, invoked from `06-coding-run.md`):** the findings
join that wave's review output and are fixed by the wave's remediation step alongside code-review and
security-review findings, before the wave's tickets-audit. The wave does not run the 3-retry gate
loop; unresolved HIGHs from a wave-scoped contracts audit are handled by that wave's remediation and,
if still open, surface at the end-of-implementation full sweep — they do not independently halt the
wave.

---

## Principles (carried from the source skill)

- **Contracts describe decisions, not aspirations.** Undecided values are marked open or tokenised —
  never filled with a plausible guess presented as fact.
- **Every state needs a routing spec.** Type coverage ≠ behavior coverage.
- **Cross-contract facts sync in one pass.** Don't fix one file and defer the sibling.
- **Negative decisions are decisions.** "There is no X" / "X is not gated by Y" are first-class specs.
- **An AI reviewing its own output is not a reviewer** — so nothing in a one-shot run is `✅ Live`,
  and a self-promoted Live status is a HIGH finding.
- **Security must model *this* product.** A threat model that would read identically for any app has
  not been written.
- **The auditor reports; it never edits.** Fixing belongs to the improve loop.
