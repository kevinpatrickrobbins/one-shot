# Implement (Stage 6) & Remediate (Stage 8) — the wave loop

> Distilled from: the coding-run command + code-review + security-review skills. Re-sync when: any of those change.

This is the **coding engine** of a `one-shot` run. It powers two stages of the pipeline
(`00-orchestration.md` §3, §6–§7):

- **Stage 6 `implement`** — turn the `open` tickets in `docs/TICKETS.md` into committed, green code,
  wave by wave, until none remain.
- **Stage 8 `remediate`** — run that *same* engine on the remediation tickets that
  `07-codebase-audit.md` filed, capped by a cycle budget.

Both stages are dispatched to a **fresh subagent** by the orchestrator, which stays lean in the main
context. The subagent does the heavy work and returns one small JSON object (§9). The orchestrator
owns all id numbering and the run-state ledger.

Everything the engine needs is distilled into this file. Do **NOT** call `code-review`,
`security-review`, or `contracts-audit` as external skills at runtime — their wave-review essentials
are inlined below (§5–§6). The *one* sibling reference this file legitimately points to at runtime is
`04-contracts-audit.md`, invoked with a **scoped** (`named-contracts`) file set for the contracts the
wave touched (§6.3).

---

## 0. Autonomous / no-stop contract (read this first)

The source `coding-run` command pauses for a human at several points. **In one-shot every one of
those pauses is removed.** The engine runs unattended; it never asks "should I continue?". It has
exactly three ways to handle something it cannot cleanly do, and none of them halts the run unless
the situation is genuinely fatal:

1. **Per-ticket skip-and-log** *(from coding-run Phase 3)* — an individual ticket that can't be
   completed cleanly (ambiguous spec, a test failure that needs a product judgment) is **skipped,
   its status left `open`/`blocked` with a note, and logged as deferred**. The wave and the run
   continue. This is a per-ticket event, *not* a run halt.

2. **DEFER a decision** *(replaces coding-run's "halt and surface" cases)* — where coding-run would
   stop and ask a human (a schema migration needing a data-backfill decision; a change to
   authn/authz or tenant-isolation boundaries; any low-stakes choice with no contract answer), the
   engine instead **makes a best-effort decision, marks it inline with `[[DECISION D-NNN: <short>]]`
   at every use site, and proposes it** in the result's `decisions` array. The orchestrator
   reconciles the id into `DECISIONS.md` → *Deferred*. See `08-decisions-ledger.md`. The run
   continues with the chosen placeholder wired in.

3. **BLOCK an action** *(the immutable safety boundary)* — if completing a ticket would require
   credentials, spend money, be irreversible, modify access controls, or reach the outside world
   (real deploy, real email, account creation, real secrets), the engine **does not attempt it**.
   It marks the spot `[[BLOCKED B-NNN]]`, wires a safe placeholder (e.g. a `.env.example` key, never
   a real secret), and proposes it as a blocked decision. See `08-decisions-ledger.md`. The ticket is
   left short of the blocked step; the run continues.

**The schema / authn / authz / tenant-isolation cases specifically:** coding-run halts on these.
one-shot does **not** halt. Make the safest best-effort decision and **DEFER** it (`[[DECISION]]`),
*unless* it needs credentials or an irreversible/outside-world action, in which case **BLOCK** it
(`[[BLOCKED]]`). Either way, note it loudly on the ticket and in the wave review so the security pass
(§6.2) scrutinises it. A run-shape question is never asked of the human either (§1).

The **only** non-Finish stop is a fatal/`blocked` *stage* condition per `00-orchestration.md` §5 (a
prerequisite artifact is missing, or the code genuinely cannot be made to build after the gate-retry
budget). A skip, a DEFER, or a BLOCK is never that.

> **id ownership.** The subagent *proposes* `D-`/`B-` decisions in its result and writes the inline
> token with the id it expects the orchestrator to assign; the **orchestrator owns final numbering**
> and reconciles `DECISIONS.md` (`00-orchestration.md` §4). Treat the number in a freshly-written
> token as provisional.

---

## 1. Run shape — decided autonomously, never asked

coding-run Phase 2 presents A/B/C/D run-shape options to the human via AskUserQuestion. **one-shot
removes that prompt and picks the shape itself.**

**Default run shape: dependency-cascade — run until no open implementation tickets remain.** This is
coding-run's "D — run until done", and it is correct for one-shot because the run owns its whole
backlog and its mandate is to ship all of it. The engine builds the dependency-ordered wave plan
(§3) over *every* reachable `open` ticket and waves through it until the backlog is empty.

There is no interactive `modify` step. If `budget` or the orchestrator narrows scope (e.g. a future
`--area` style restriction passed down in the dispatch), honour that filter when selecting the
ticket set, but still run the filtered set to completion without asking.

---

## 2. Detection — distilled and simplified

coding-run probes many possible ticket sources, package managers, and CI providers. **one-shot's
project is known**, so the multi-source probe collapses to a few fixed facts plus an auto-detect of
the build/test commands:

- **Ticket source — fixed.** Always `docs/TICKETS.md` (the flat-file backlog seeded at stage 4; see
  `05-tickets.md`). **No** Airtable / Linear / GitHub-Issues detection. Status lifecycle is the
  one-shot flat-file one: `open` · `in-progress` · `blocked` · `closed`.
- **VCS — fixed.** `git`, committing directly on the run's working branch. There is no PR/`gh`
  workflow and no AskUserQuestion about commit policy — the run owns the repo and commits directly
  (one-shot is the solo "developer"). The orchestrator records the **wave base commit** before each
  wave starts (§3, §8).
- **Package manager + gate commands — auto-detect** (this part is kept from coding-run because it
  depends on the stage-2 stack choices, which vary per run):
  - lockfile → manager: `pnpm-lock.yaml`→pnpm · `bun.lockb`→bun · `yarn.lock`→yarn ·
    `package-lock.json`→npm · `Cargo.toml`→cargo · `go.mod`→go · `pyproject.toml` (+`uv.lock`→uv /
    `poetry.lock`→poetry / else pip).
  - read `package.json` scripts (or the stack equivalent — `Cargo`/`go test`/`pytest`/etc.) for
    `build`, `test`, `typecheck`, `lint`. **Record only the gates that exist; the gate (§4) runs only
    those.** A project with no `typecheck` script simply doesn't run one.
- **CI — optional, simplified.** If `.github/workflows/*.yml` exists, the gate may watch it
  (§4, CI sub-step) with a bounded retry budget; if there is no CI, the gate is purely the local
  build+test and the CI sub-step is skipped. No `glab`/GitLab multi-provider probe.
- **Contract paths — fixed.** Contracts live under `docs/architecture/**` (written by stage 3). The
  scoped contracts-audit (§6.3) reads from there.
- **Isolation paths — detect by pattern** (these force a ticket into its own wave + a rebuild step,
  carried from coding-run Phase 1a): schema/migration paths (`**/migrations/**`, `**/schema/**`,
  `prisma/schema.prisma`); built shared packages (a `packages/*/src/` whose package has a tracked
  `dist/`); anything the contracts mark "do not edit by hand" (generated code).

**Pre-flight** (cheap, once at stage start): `git status --porcelain` to confirm a known-clean tree
(stray pre-existing drift is noted, not "asked about"); confirm the working branch; run the
`typecheck`/`build` gate once — if it is already red on code this stage hasn't touched, that is a
fatal/`blocked` condition (pre-existing breakage poisons every per-ticket gate downstream) and is
surfaced per `00-orchestration.md` §5, not worked around.

---

## 3. The wave loop (Stage 6 `implement`)

```
build dependency-ordered wave plan over ALL open tickets (run-until-done)
repeat:
    record pre-wave high-water mark (max existing T-NNN) and the wave BASE COMMIT
    plan this wave  ............................ §3.1  (dependency-ordered, isolation-aware)
    for each ticket in the wave (sequentially):
        implement + per-ticket gate + commit  .. §3.2
    wave gate: build + tests/CI green  ......... §4
    wave review (INLINE; self-contained)  ...... §5–§6
        code-review essentials  ................ §6.1
        security-review essentials  ............ §6.2
        scoped contracts-audit (named-contracts) §6.3  → 04-contracts-audit.md
    remediate the review findings  ............. §7
    record E (executed set) and N (created set); persist wave base  §8
    tickets-audit (scope=delta) over E ∪ N ∪ blast-radius  §8  → 05-tickets.md Part B
until no open implementation tickets remain
tickets-audit (scope=full) ONCE  ............... §8  → 05-tickets.md Part B
return stage result  ........................... §9
```

The loop is **dependency-cascade by default** (§1): it keeps producing waves until the backlog has no
`open` implementation ticket left, then runs exactly one full-backlog tickets-audit sweep before the
stage hands off to `07-codebase-audit.md`.

### 3.1 Plan the wave (dependency-ordered)

From the `open` tickets, build the dependency graph from each ticket's `Depends on:` line (the format
in `05-tickets.md` Part A). A ticket is **runnable** when it has no open blocker. Select this wave as
the runnable frontier, then:

- **Order within the wave** so dependencies precede dependents (topological order over `Depends on`).
- **Isolation-required tickets get their own wave** (§2 isolation paths). A schema/migration ticket,
  or a built-shared-package ticket, runs alone so its rebuild/migration can't be entangled with
  unrelated edits in the same diff range.
- Prefer grouping the rest by `Area` so the wave's diff is cohesive and the wave review reads as one
  coherent change.

Keep waves modest — a wave is a review unit, not the whole backlog. A handful of related tickets per
wave keeps the diff range (`§4`) and the delta tickets-audit blast radius (`§8`) tractable.

### 3.2 Per-ticket: implement → gate → commit

For each ticket in the wave, **sequentially** (never interleave two tickets' edits — it muddies the
per-ticket commit and the review):

1. Read the ticket from `docs/TICKETS.md`. Pair `T-NNN` with its title on first mention. Read the
   **`Source contract`** clause it cites under `docs/architecture/**` — that clause is the spec; the
   ticket body is the requirement.
2. Set the ticket `in-progress`.
3. **Implement** to satisfy every acceptance criterion. Follow existing project patterns; do not
   invent scope beyond the ticket + its contract clause. If you discover work the contracts imply but
   no ticket covers, **file a follow-up ticket** (it joins set `N`, §8) — do not silently widen this
   ticket.
4. **Apply the autonomous contract (§0) the moment it bites:** ambiguous criterion an MVP can ship a
   placeholder for → `[[DECISION D-NNN]]` and keep going; a schema/data-backfill or
   authn/authz/tenant-isolation choice → best-effort decision, DEFER (`[[DECISION]]`) or, if it needs
   creds/irreversible action, BLOCK (`[[BLOCKED B-NNN]]`); a criterion that can't be done cleanly at
   all → **skip-and-log** the ticket (leave it `open`/`blocked` with a note) and move to the next.
5. **Per-ticket gate** (only the gates that exist, §2), scoped to the affected packages where the
   toolchain allows: run `typecheck` → fix; run the relevant `test` suite → fix. A ticket does not
   commit red. If a test failure needs a *product* judgment rather than a code fix, that is
   skip-and-log (step 4), not an indefinite fight.
6. If the edit touched an **isolation path** that has a build step (a shared package with a tracked
   `dist/`), run the build and **stage the generated output alongside `src/` in the same commit**.
   For a schema/migration ticket, generate/commit the migration artifact in the same commit.
7. **Commit** (per-ticket, never batched) with a HEREDOC message:
   `<type>(<scope>): T-NNN — <verb phrase>` — `type` ∈ feat/fix/chore/docs per ticket nature, `scope`
   = the ticket's Area. Put the ticket title in the body if the verb phrase doesn't carry it. Record
   the 7-char SHA on the ticket (needed for closure, §8).

   **Co-implemented tickets (the exception to one-ticket-one-commit).** Prefer one ticket per commit.
   But a single commit **MAY** close **multiple tightly-coupled tickets** when splitting them would
   break a coherent change (e.g. a type and the one call-site that must change with it). When it does,
   **reference ALL the ticket ids in the subject** — `feat(cli): T-012,T-013 — <verb phrase>` — and
   record that same SHA on **each** of those tickets at closure (§8). This is the deliberate exception
   to the "one ticket, one commit" principle, used only for a genuinely inseparable change; it does
   **not** license routinely batching unrelated tickets into one commit. The wave's executed set `E`
   tracks these tickets explicitly (it is the planned/closed set, not the commit count), so a shared
   commit does not distort the delta tickets-audit scope (§8; `05-tickets.md` Part B blast radius).

A ticket that finished all criteria is **eligible for closure**, but the *actual* close happens after
the wave gate + review + delta-audit confirm it (§8) — so a ticket the wave's own review reverts
isn't prematurely closed.

---

## 4. The wave gate — build + tests/CI green

After all of a wave's tickets are implemented and committed, the **wave gate** must be green before
the review runs. This is the gate the orchestrator's wave loop enforces (`00-orchestration.md` §6–§7,
"per wave: build + tests/CI green"):

1. **Build succeeds** — run the project's `build` (if one exists). A failing build fails the wave.
2. **Tests/CI green** — run the full relevant `test` suite (and `typecheck`/`lint` if they exist) over
   the wave's changes. All green.
3. **CI watch (only if CI was detected, §2):** push the working branch and watch the run
   (`gh run watch --exit-status`, bounded timeout). On red: classify **flaky** (transient infra /
   known-flaky) vs **real** (deterministic failure). Flaky → rerun failed jobs, counting against a
   retry budget. Real → fix, commit `fix(ci): wave N — <issue>`, re-watch. Cap at a small number of
   remediation passes (mirror coding-run's 3); exceeding it is handled as a gate failure, not a
   human prompt.

**Run only the gates that exist** in the project (§2) — exactly as coding-run detects. A project
without a build script skips step 1; without CI, skip step 3 and the gate is the local build+test.

**On gate failure:** this is the orchestrator's standard gate behaviour (`00-orchestration.md` §5) —
fix within the engine and re-gate, up to `budget.max_gate_retries` (default 3). Still red after the
budget on a genuinely unbuildable state → the stage is `flagged` (a RISK is logged) or, if a
prerequisite is truly missing, `blocked`. The gate is never satisfied by asking a human.

---

## 5. Wave review — inline, self-contained, continuous

coding-run Phase 4 spawns three parallel review agents that call the `code-review`, `security-review`,
and `contracts-audit` **skills**. **one-shot does not call those skills at runtime.** Their essentials
are distilled inline below (§6.1 code-review, §6.2 security-review) and the contracts check is the
scoped sibling reference (§6.3). The wave-review subagent runs all three review lenses over the wave's
diff range and emits **one deduplicated findings list**.

**Diff range:** `git diff <wave-base>..HEAD` — the wave base commit recorded in §3 (equivalently
`HEAD~N..HEAD` where N = the wave's ticket+remediation commit count). Review only what the wave
changed.

> **Relationship to `07-codebase-audit.md` (intentional overlap — do NOT dedupe).** This wave review
> is the **light, continuous** security/quality layer: cheap, every wave, scoped to the wave's diff,
> catching regressions while they are one commit old. `07-codebase-audit.md` is its **comprehensive
> superset**: the full 27-dimension audit run once over the whole codebase at stage 7. They overlap
> on purpose — the wave review is fast and local; the codebase audit is thorough and global. A
> maintainer should **keep both**; the redundancy is the design (defence in depth), not duplication
> to be removed. Do not water down the wave review on the grounds that "the codebase audit will catch
> it later" — catching it now is the point.

Each finding in the deduplicated list is one object:
`{ id, lens: "code"|"security"|"contracts", severity: "critical"|"high"|"medium"|"low",
location: "file:line", issue, fix_hint }`. (Finding ids here are review-local, like the auditor-local
`F-NNN` in `04-contracts-audit.md`; they are distinct from the orchestrator's global `D-/B-/R-`
ledger.) Severity calibration across all three lenses follows the shared rule: **if you cannot
construct the concrete bad outcome, drop a level**; bias toward few, high-confidence highs.

---

## 6. The three review lenses (distilled inline)

### 6.1 Code-review essentials *(distilled from the `code-review` skill)*

Review the wave diff for **correctness, bugs, drift, and cross-file consistency**:

- **Correctness & bugs** — logic errors, off-by-one, unhandled null/undefined, wrong async handling
  (missing `await`, unhandled rejection, blocking the event loop), incorrect error handling
  (swallowed errors `catch {}`; should handle or propagate with context), edge cases the acceptance
  criteria implied but the code misses.
- **Drift from project patterns** — does the new code match how the rest of the repo (and the cited
  contract) does this? New code that reinvents an existing utility, ignores an established convention,
  or contradicts its `Source contract` clause is drift.
- **Cross-file consistency** — a change in one file that leaves a caller, a type, a sibling module, or
  a test stale; a renamed symbol not updated at every site; a type/interface that no longer matches
  its usage.
- **Quality (lower severity unless it causes a bug)** — duplication (DRY), functions doing too much,
  deep nesting, magic numbers/strings, poor naming, incomplete type coverage.
- **Testing** — new code with no test covering its behaviour; tests that assert nothing meaningful;
  missing edge cases; flaky patterns. A non-trivial ticket whose acceptance criteria aren't actually
  exercised by a test is a finding.

Common flags: SQL built by string concatenation instead of parameterised queries; N+1 queries in a
loop instead of a batch; swallowed errors. Cite `file:line`, say *why*, give a concrete `fix_hint`.

### 6.2 Security-review essentials *(distilled from the `security-review` / codebase-audit security pass)*

Review the wave diff against the **OWASP-aligned** categories below. Enumerate any **trust boundary**
the wave added or touched (an HTTP route, server action, webhook receiver, queue consumer, cron job,
file-upload handler) and check each:

- **Authentication** — passwords hashed with a real KDF (argon2id/bcrypt/scrypt), never MD5/SHA-direct
  or plaintext; session cookies `httpOnly` + `secure` + `sameSite`; JWTs *verified* not merely
  decoded, never `alg:none`, no fallback secret (`JWT_SECRET || "dev-secret"`); reset/verification
  tokens single-use and time-limited.
- **Authorization (the most-missed category)** — every route/action that reads or mutates a resource
  checks the **caller is allowed to access *this specific* resource**, server-side, against the
  caller's identity — not merely filtered in the UI and not trusting a client-supplied id. Admin/
  privileged capabilities are gated by an explicit role/permission check, not just hidden.
- **Tenant isolation (if the product is multi-tenant)** — `tenantId` (or equivalent) is a
  **server-enforced** boundary on **every** data path the wave touched, *including async workers,
  exports, and background jobs*. No cross-tenant read/write is reachable by changing an id. (If the
  product is single-tenant, this is satisfied — but a wave that introduces a tenant concept must
  enforce it.)
- **Secrets** — no secret in source; nothing sensitive behind a client-exposed prefix
  (`NEXT_PUBLIC_*` / `VITE_*` / `EXPO_PUBLIC_*` / `PUBLIC_*`); no secret in a browser bundle, an LLM
  prompt, a log line, an error response, or a committed `.env`. A real key in the diff is critical —
  and should have been a `[[BLOCKED B-NNN]]` per §0.
- **Injection & untrusted input** — SQL (parameterise, never concatenate); command injection
  (`exec(userInput)`); NoSQL operator injection from request bodies; prototype pollution; path
  traversal on file reads/uploads; **XSS** (`dangerouslySetInnerHTML` / `v-html` / `{@html}` without
  sanitisation, reflected unsanitised query params). Untrusted input is validated server-side at each
  boundary.
- **Other OWASP surfaces touched by the wave** — CSRF protection on cookie-auth state-changing
  endpoints; security headers (CSP, HSTS, `X-Content-Type-Options`, `X-Frame-Options`) where the wave
  adds responses; rate limiting / abuse protection on unauthenticated or high-value endpoints (login,
  signup, reset, public APIs); **webhook signature verification** where third-party callbacks were
  added; verbose-error / user-enumeration leaks.
- **Agentic-code red flags** (one-shot writes the code, so look hard) — temporary auth bypasses
  (`if (NODE_ENV==='development') return next()` shipped to prod, `// temporarily skip auth`),
  commented-out middleware, `if (true) return next()`, demo/mock creds (`admin@example.com`,
  `password123`, `god-mode`, `x-test-bypass`), fail-open `try { authCheck() } catch { /* allow */ }`,
  `roles:['*']`, `eval`/`new Function` on input, disabled TLS verification (`rejectUnauthorized:false`),
  wildcard CORS on authenticated endpoints. **Any of these in a shipped path is critical** — cite the
  exact `file:line`.

**Pay special attention to anything the wave DEFERRED or BLOCKED under §0** that touched authn/authz,
tenancy, or secrets — those are exactly the boundaries this lens exists to scrutinise. Use the shared
severity rule (construct the attack chain; if you can't, drop a level).

### 6.3 Scoped contracts-audit *(invoke `04-contracts-audit.md`)*

For the contracts the wave **touched** (any contract clause a wave ticket cited as its `Source
contract`, plus any contract whose subject the wave's code changed), run the contracts-audit at
**`scope = named-contracts`** per `04-contracts-audit.md`. Pass the exact list of contract paths; the
audit checks those files (cross-checks against their siblings and the pre-owned `STACK.md` /
`01-product/*` are fair game, but the audited set is not expanded). Its security-design section (§S)
runs only if one of the named contracts is `security.md` or otherwise defines a boundary/tenancy/
auth/data concern.

This is the wave-scoped half of contracts-audit (the stage-3 gate is the full `all-contracts` half).
Its findings join the wave's deduplicated review list (lens `contracts`) and are fixed by the wave's
remediation step (§7) — the wave does **not** run the contracts-audit's own 3-retry gate loop; an
unresolved HIGH from a wave-scoped contracts audit is carried by remediation and, if still open,
surfaces at the end-of-implementation `full` tickets-audit / the stage-7 codebase audit. It does not
independently halt the wave (`04-contracts-audit.md`, "Wave-scoped behavior").

---

## 7. Remediate the review findings (within the wave)

Walk the deduplicated findings list (§5) and resolve each before the wave closes:

- **Clean, root-cause fix → apply it**, then re-run the per-ticket/wave gate (§4) on the affected
  area. Commit as `chore(review): wave N — <summary>` (one cohesive commit, or one per finding if
  unrelated). These commits are part of the wave diff range and count toward `N` only if they file new
  tickets — a plain fix does not create a ticket.
- **Needs a decision (no clean code fix)** → apply the autonomous contract (§0): low-stakes →
  `[[DECISION D-NNN]]` and proceed; needs creds/irreversible → `[[BLOCKED B-NNN]]`. Never fabricate a
  product decision as if it were settled.
- **Genuinely can't fix this wave** → file a follow-up ticket (joins set `N`, §8) referencing the
  finding, and (if it's a real quality/security gap that survived) let it surface to the codebase
  audit. A critical security finding that can't be fixed in-wave and can't be safely deferred is a
  RISK candidate the orchestrator logs.

Re-run the wave gate (§4) after remediation so the wave ends green.

---

## 8. Record E / N / wave-base, then the delta tickets-audit

**The wave loop is responsible for recording the three facts that `05-tickets.md`'s `scope=delta`
blast-radius computation depends on.** State them explicitly in the wave's bookkeeping (the
orchestrator persists them in run-state):

- **`E` — the executed set:** the ticket ids this wave worked (the wave plan from §3.1; equivalently
  every ticket the wave moved to `in-progress`/`closed`).
- **`N` — the created set:** tickets *filed during* this wave (follow-ups discovered while
  implementing §3.2 or remediating §7). `N` = every `T-NNN` whose id is **above the pre-wave
  high-water mark** the wave recorded at its start (§3). The orchestrator owns numbering, so "ids
  allocated this wave" is exactly `N`.
- **the wave base commit:** the commit the wave branched from, recorded **before** the first ticket's
  edits (§3). `05-tickets.md` uses `git diff --name-only <wave-base>..HEAD` to compute the
  file-overlap edges of the blast radius.

**Ticket closure happens here** (after the wave is green and reviewed): for each fully-satisfied
ticket, write its `docs/LOGBOOK.md` entry (date, `T-NNN`, title, SHA, one-line outcome), record the
commit SHA on the ticket, set it `closed`, and move it to the Closed section. Then **cascade-unblock**:
for every downstream ticket whose last blocker just closed, remove the dependency and flip
`blocked`→`open` (this is the dependency-drift case the delta audit re-checks).

**Then run `tickets-audit (scope=delta)`** per `05-tickets.md` Part B over the set **`E ∪ N ∪ blast-
radius`** (blast radius = the transitive `Depends on` closure of `E ∪ N`, unioned with file-overlap
tickets from the wave's changed paths). This catches a wave that **silently completed or obsoleted a
not-yet-touched ticket** without rescanning the whole backlog. A *critical* finding in the delta set
fails the wave: the loop reconciles it (close/flag the affected ticket, fix the drift) before the next
wave; warnings/notices are logged and the loop continues.

**When no `open` implementation ticket remains**, the cascade-default loop ends. Run **one
`tickets-audit (scope=full)`** (`05-tickets.md` Part B) — a single whole-backlog sweep that is the
safety net for drift the per-wave deltas didn't reach — before the stage returns and the pipeline
advances to `07-codebase-audit.md`. An unresolved critical in the full sweep becomes a RISK (logged by
the orchestrator), not a halt.

---

## 9. Stage result the subagent returns

At the end of the stage (whether `implement` or `remediate`), the subagent returns **exactly this JSON
object and nothing else** (it slots into `00-orchestration.md` §4). The orchestrator owns id
numbering, reconciles decisions, and updates run-state from it:

```json
{
  "stage": "implement",
  "status": "done",
  "artifacts": ["docs/TICKETS.md", "docs/LOGBOOK.md", "docs/audits/tickets-audit-2026-05-31.md"],
  "gate": { "ran": true, "build": "green", "tests": "green", "waves": 4, "passed": true },
  "decisions": [
    { "id": "D-014", "type": "deferred", "summary": "soft-delete retention window for T-031", "placeholder": "30 days" },
    { "id": "B-003", "type": "blocked", "summary": "Stripe live key for billing webhook (T-040)", "placeholder": ".env.example: STRIPE_SECRET_KEY=" }
  ],
  "notes": "Shipped 18 tickets across 4 waves; 1 ticket skipped (ambiguous spec, left open); full tickets-audit clean."
}
```

- **`stage`** — `"implement"` for stage 6, `"remediate"` for stage 8.
- **`status`** — the subagent-driven model: `done` · `done_with_concerns` · `needs_context` ·
  `blocked` (`00-orchestration.md` §4). Use `done_with_concerns` when waves shipped but skips/RISK
  candidates remain; `blocked` only for a genuinely fatal/unbuildable state (§0).
- **`artifacts`** — always `docs/TICKETS.md`; plus `docs/LOGBOOK.md` if updated and the
  `docs/audits/tickets-audit-*.md` report(s) the delta/full sweeps wrote.
- **`gate`** — the wave-gate outcome (build/tests green; wave count). For `remediate`, also report the
  re-audit outcome and the cycle count (§10).
- **`decisions`** — every DEFER (`type:"deferred"`) and BLOCK (`type:"blocked"`) the engine made, so
  the orchestrator reconciles `DECISIONS.md`. The subagent proposes; the orchestrator assigns final
  ids.
- **`notes`** — one or two sentences for the logbook (waves shipped, tickets skipped + why, audit
  result).

The engine does **not** print the verbose end-of-run report coding-run Phase 10 prints to a human —
that report is the orchestrator's inline **Finish** stage (`00-orchestration.md` §8), assembled from
these stage results across the whole pipeline.

---

## 10. Remediate (Stage 8) — the same engine, capped by a cycle budget

`remediate` reuses this entire engine on the **remediation tickets that `07-codebase-audit.md`
filed** into `docs/TICKETS.md` (`00-orchestration.md` §3, §7). The wave loop (§3–§8) is identical —
same dependency-ordered waves, per-ticket commits, wave gate, inline wave review (§5–§6), per-wave
delta tickets-audit — the only differences are the **ticket set** (the audit's remediation tickets,
not the original backlog) and the **outer cycle cap**:

```
cycle = 0
repeat:
    run the wave loop (§3–§8) over the OPEN remediation tickets   # cascade-to-done, as in stage 6
    re-run codebase-audit (07-codebase-audit.md)                  # the re-audit between cycles
    cycle += 1
until  (no critical/high audit findings remain)  OR  (cycle == budget.max_remediation_cycles)
any finding STILL OPEN after the budget  →  RISK (logged by the orchestrator), NOT another cycle
tickets-audit (scope=full) ONCE   # one full sweep after remediation (05-tickets.md Part B)
```

- **Budget:** `budget.max_remediation_cycles` (default **3**, `00-orchestration.md` §2). Each cycle is
  *fix the open remediation tickets with the wave loop → re-audit*. The re-audit between cycles is the
  full `07-codebase-audit.md`, which may file **new** remediation tickets (they join the next cycle's
  set and count toward `N` for that cycle's delta audits).
- **Termination:** the loop stops when a re-audit shows **zero critical/high** findings, or when the
  cycle budget is hit. **It is never an infinite loop** — any critical/high finding still open after
  `max_remediation_cycles` is converted to a **RISK** by the orchestrator (`00-orchestration.md` §5;
  `08-decisions-ledger.md` → Risks), the stage is marked `flagged`, and the pipeline **continues**.
  Lower-severity findings that remain are likewise carried as flags, not looped on.
- **After remediation:** run **one `tickets-audit (scope=full)`** (`05-tickets.md` Part B) so the
  backlog is reconciled against the post-remediation codebase before the run reaches Finish.
- **Stage result:** the §9 object with `"stage": "remediate"`; `gate` reports the final re-audit
  outcome and the `cycle` count reached; any budget-exhausted findings are reflected as the
  orchestrator's RISK flags (the subagent surfaces them in `notes` and the audit report, the
  orchestrator allocates the `R-NNN`s).

---

## Principles (carried from the sources)

- **Run unattended.** No AskUserQuestion, no "halt and surface." Every human decision is a DEFER, a
  BLOCK, or a per-ticket skip-and-log — never a stop (§0). The only hard stop is a fatal/`blocked`
  stage condition.
- **One ticket, one commit, one gate.** Per-ticket commits with the gate green before each (§3.2);
  the wave gate green before the review (§4).
- **The wave review is the continuous safety layer**, deliberately overlapping the comprehensive
  `07-codebase-audit.md` — keep both (§5).
- **Authz, tenancy, and secrets get extra scrutiny** precisely because they're the cases coding-run
  would have stopped for; here they're DEFERRED/BLOCKED loudly and the security lens re-checks them
  (§6.2).
- **Record E / N / wave-base every wave** — the delta tickets-audit's blast radius is computed from
  them, not guessed (§8).
- **Evidence over assertion.** Every review and audit finding cites `file:line` / commit / contract
  clause; severity follows "if you can't construct the bad outcome, drop a level."
- **The engine reports; the orchestrator decides ids and writes the human report.** The subagent
  returns the §9 JSON and nothing else.
