# one-shot Skill — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the `one-shot` skill — a self-contained, shareable orchestrator that turns a one-line concept into an audited, building, test-green codebase, unattended and resumable.

**Architecture:** A subagent-driven orchestrator (`SKILL.md`) reads/writes `.one-shot/run-state.json`, dispatches each pipeline stage to a fresh subagent pointed at a `references/NN-*.md` procedure, runs a quality gate after each producing stage (retry ≤3 → proceed-with-flag), and defers all human-only decisions to `DECISIONS.md`. Procedures are distilled from the author's existing skills (`prd`, `kickstart`, `contracts-audit`, `tickets-audit`, `coding-run`, `codebase-audit`); the only net-new logic is the stack/infra stage.

**Tech Stack:** Markdown skill + reference files + JSON templates. No runtime code beyond small validation/eval scripts (Python). Distribution: own git repo, PolyForm Shield 1.0.0.

**Spec:** `../../DESIGN.md` (repo root `DESIGN.md`). Every task below traces to a spec section.

---

## Validation model (read before executing)

Because the deliverable is a skill, not application code, "tests" are **behavioral**, not unit:

- **Coverage check** — for each distilled reference, list the load-bearing items in the source skill, then confirm each appears (adapted) in the new reference. A checklist, run by the implementing agent.
- **Dry-run eval** — after a phase, run the skill (or the stage in isolation) on a tiny throwaway concept in a temp dir and inspect the artifacts. For producing stages, dispatch a judge subagent against the relevant rubric (reuse the `prd` 10-dimension rubric pattern from `C:\Users\KPR\.claude\skills\prd-workspace\prd-quality-rubric.md`).
- **Schema validation** — JSON templates (`run-state.json`) are validated by a tiny parse/shape script.

"No placeholders" still holds: each task names exact files, the exact source to distill from, the exact sections/coverage required, and a concrete validation. It does **not** reproduce full prose content (that would be authoring the skill twice) — it pins structure and acceptance criteria so the content is produced correctly and verified.

**Decomposition note:** the phases are sequential-dependent (each builds on the orchestration contract from Phase 1), so this is one phased plan, not separable sub-plans. Execute and validate phase-by-phase.

---

## File structure (locked here)

```
one-shot/
├── LICENSE.md              ✅ done (PolyForm Shield 1.0.0)
├── DESIGN.md               ✅ done (the spec)
├── README.md               Task 1
├── VERSION                 Task 2
├── CHANGELOG.md            Task 2
├── MAINTENANCE.md          Task 2  (re-sync map)
├── SKILL.md                Task 7
├── commands/one-shot.md    Task 8
├── references/
│   ├── 00-orchestration.md     Task 5
│   ├── 01-prd.md               Task 9
│   ├── 02-stack-infra.md       Task 10
│   ├── 03-contracts.md         Task 11
│   ├── 04-contracts-audit.md   Task 12
│   ├── 05-tickets.md           Task 13
│   ├── 06-coding-run.md        Task 14
│   ├── 07-codebase-audit.md    Task 15
│   └── 08-decisions-ledger.md  Task 6
├── assets/templates/
│   ├── run-state.json          Task 3
│   ├── DECISIONS.md            Task 4
│   ├── LOGBOOK.md              Task 4
│   ├── TICKETS.md              Task 4
│   └── contract-template.md    Task 4
└── evals/                      Task 17
    ├── evals.json
    └── e2e-rubric.md
```

Source skills to distill from:
- `prd`: `C:\Users\KPR\.claude\skills\prd\SKILL.md` + `references\research-mode.md`
- `prd` rubric: `C:\Users\KPR\.claude\skills\prd-workspace\prd-quality-rubric.md`
- `kickstart`: `C:\Users\KPR\.claude\skills\kickstart\SKILL.md` (+ its `references/`)
- `coding-run`: `C:\Users\KPR\.claude\commands\coding-run.md` (note: its Phase 4 wave-review invokes the two skills below — distill their essentials too)
- `code-review` + `security-review`: the skills coding-run's wave review calls (distill a lighter inline checklist into `06`, for self-containment)
- `tickets-audit`: `C:\Users\KPR\.claude\commands\tickets-audit.md`
- `codebase-audit`: `S:\agents\skills\codebase-audit\codebase-audit-skill\` (SKILL.md + references/)
- `contracts-audit` / `tickets-and-logbook`: shared-skills (read via the skill loader)

---

## Phase 0 — Repo meta files

### Task 1: README.md
**Files:** Create `README.md`
**Model:** `S:\agents\skills\codebase-audit\codebase-audit-skill\README.md` (structure).
**Spec:** DESIGN §1, §4, §7.

- [ ] **Step 1:** Write `README.md` with these sections (acceptance = all present):
  - One-paragraph pitch (from DESIGN §1).
  - The pipeline diagram (concept → … → done) from DESIGN §5.
  - **Install** (copy repo to skills dir; copy `commands/one-shot.md` to commands dir; verify with `/one-shot`).
  - **Usage** (`/one-shot "<concept>" [target-dir]`; what it produces; resume by re-running).
  - **Safety & deferral model** (DESIGN §7 — what it defers vs. blocks; "never creates accounts, spends money, handles secrets, or deploys"). This section is load-bearing for trust — keep it prominent.
  - License line (PolyForm Shield 1.0.0).
- [ ] **Step 2 (validate):** Re-read; confirm a stranger could install and run it from the README alone, and understands what it will and won't do autonomously.
- [ ] **Step 3 (commit):** `git add README.md && git commit -m "docs: add README"`

### Task 2: VERSION, CHANGELOG.md, MAINTENANCE.md
**Files:** Create `VERSION`, `CHANGELOG.md`, `MAINTENANCE.md`
**Spec:** DESIGN §4, §9.

- [ ] **Step 1:** `VERSION` = `0.1.0`.
- [ ] **Step 2:** `CHANGELOG.md` with `## [Unreleased]` and `## [0.1.0] - 2026-05-30` (Added: initial skill).
- [ ] **Step 3:** `MAINTENANCE.md` — reproduce the distillation map (DESIGN §9 table) as the "re-sync from source" guide: for each reference, its source skill and when to refresh it.
- [ ] **Step 4 (commit):** `git add VERSION CHANGELOG.md MAINTENANCE.md && git commit -m "docs: version, changelog, maintenance map"`

---

## Phase 1 — Orchestration core (the spine)

This phase produces a runnable orchestrator with stage logic stubbed, so the loop/resume/gate machinery can be validated before any stage content exists.

### Task 3: run-state template + schema validator
**Files:** Create `assets/templates/run-state.json`, `assets/templates/validate_run_state.py`
**Spec:** DESIGN §6.2.

- [ ] **Step 1:** Write `run-state.json` exactly per DESIGN §6.2 (schema_version, concept, target_dir, current_stage, budget.max_gate_retries=3, the 9 stages with status, the flags array). Use `"status": "pending"` for all stages as the template default.
- [ ] **Step 2 (write the check):** Write `validate_run_state.py` — loads the JSON, asserts: all 9 stage keys present (`init,prd,stack_infra,contracts,tickets,implement,code_audit,remediate,finish`), every `status` ∈ {pending,in_progress,done,flagged,blocked}, `budget.max_gate_retries` is an int.
- [ ] **Step 3 (run it, expect pass):** `python assets/templates/validate_run_state.py assets/templates/run-state.json` → prints OK.
- [ ] **Step 4 (commit):** `git add assets/templates/ && git commit -m "feat: run-state template + validator"`

### Task 4: project-artifact templates
**Files:** Create `assets/templates/DECISIONS.md`, `LOGBOOK.md`, `TICKETS.md`, `contract-template.md`
**Source:** `DECISIONS.md` from DESIGN §7.3; `contract-template.md` distilled from kickstart's `references/contract-template.md`; `TICKETS.md`/`LOGBOOK.md` from kickstart's bootstrap-files.
**Spec:** DESIGN §4, §7.3.

- [ ] **Step 1:** `DECISIONS.md` template = the three-section format from DESIGN §7.3 (Deferred / Blocked / Risks tables) with header and empty tables.
- [ ] **Step 2:** `contract-template.md` = kickstart's contract shape (status header → purpose/scope → numbered sections → files index → open questions).
- [ ] **Step 3:** `TICKETS.md` + `LOGBOOK.md` = kickstart bootstrap stubs (ticket schema; kickoff log entry placeholder).
- [ ] **Step 4 (validate):** Coverage check — each template matches its source's required fields.
- [ ] **Step 5 (commit):** `git add assets/templates/ && git commit -m "feat: project-artifact templates"`

### Task 5: references/00-orchestration.md (the engine)
**Files:** Create `references/00-orchestration.md`
**Spec:** DESIGN §6 (all), §3 (gate policy), §12 (resolve the stage→orchestrator result schema here).

- [ ] **Step 1:** Write the orchestration procedure:
  - The 6-step run loop (DESIGN §6.1).
  - The `run-state.json` schema + status enum + resume rule (DESIGN §6.2).
  - Gate policy: thresholds per stage, retry ≤ `max_gate_retries`, then `flagged` + log to DECISIONS RISKS; fatal → `blocked` + halt (DESIGN §6.3).
  - **The structured-result contract** every stage subagent returns to the orchestrator (resolve DESIGN §12): a JSON object `{ stage, status, artifacts:[paths], gate:{score,passed,findings:[]}, decisions:[{id,type,...}], notes }`. Define it concretely here.
  - The per-stage dispatch table: for each of the 9 stages, which reference file the subagent is pointed at, what prior artifacts it receives, and its gate.
- [ ] **Step 2 (validate):** Cross-check the dispatch table against DESIGN §5 — all 9 stages covered, gates match.
- [ ] **Step 3 (commit):** `git add references/00-orchestration.md && git commit -m "feat: orchestration engine reference"`

### Task 6: references/08-decisions-ledger.md
**Files:** Create `references/08-decisions-ledger.md`
**Spec:** DESIGN §7.

- [ ] **Step 1:** Write: the deferrable-vs-blocked taxonomy (§7.1/§7.2 lists, verbatim coverage), the greppable token conventions (`[[DECISION D-NNN: … ]]`, `[[BLOCKED B-NNN]]`), the `DECISIONS.md` format, and the rule that blocked actions are NEVER attempted (tie explicitly to the assistant's safety rules).
- [ ] **Step 2 (validate):** Confirm every example of "blocked" in DESIGN §7.2 (accounts, payment, domains, secrets, deploy, messages, access-control) is listed.
- [ ] **Step 3 (commit):** `git add references/08-decisions-ledger.md && git commit -m "feat: decisions/deferral ledger reference"`

### Task 7: SKILL.md (orchestrator entry)
**Files:** Create `SKILL.md`
**Spec:** DESIGN §1, §6; triggering guidance from the `prd`/`kickstart` description style.

- [ ] **Step 1:** Frontmatter: `name: one-shot`; a "pushy" `description` (≤1024 chars) that triggers on "build me a whole X", "one-shot a project", "take this idea to code", "autonomous build", plus the explicit `/one-shot` path. State it runs unattended and defers human decisions.
- [ ] **Step 2:** Body: the entry protocol (parse concept + optional target-dir), Init stage (create dir, `git init`, copy `run-state.json`/`DECISIONS.md` from templates), then **point to `references/00-orchestration.md` as the engine** and `08-decisions-ledger.md` for deferral. Keep SKILL.md a lean router (<500 lines); the heavy procedure lives in references.
- [ ] **Step 3:** Stop rules + resume note (re-running resumes from run-state) + the "never stop except fatal block" rule.
- [ ] **Step 4 (validate):** `description` < 1024 chars (`python -c "print(len(open('SKILL.md').read().split('---')[1]))"` as a rough check, or count the description field). Confirm body references all 9 reference files.
- [ ] **Step 5 (commit):** `git add SKILL.md && git commit -m "feat: one-shot orchestrator SKILL.md"`

### Task 8: commands/one-shot.md
**Files:** Create `commands/one-shot.md`
**Model:** `S:\agents\skills\codebase-audit\codebase-audit-skill\commands\audit.md`.

- [ ] **Step 1:** Slash-command entry: parse `$ARGUMENTS` as `"<concept>" [target-dir]`; instruct invoking the one-shot skill with those inputs; note resume behavior.
- [ ] **Step 2 (validate):** Coverage vs. the audit.md command shape.
- [ ] **Step 3 (commit):** `git add commands/one-shot.md && git commit -m "feat: /one-shot command"`

### Task 9 (Phase 1 gate): orchestration dry-run
**Files:** none (validation only)

- [ ] **Step 1:** In a temp dir, hand-simulate: dispatch a subagent told to follow `SKILL.md` + `00-orchestration.md` on concept "a tiny URL shortener", with **every stage stubbed** (each stage subagent just writes a marker file + returns the structured result). 
- [ ] **Step 2:** Confirm: `run-state.json` is created and updated; stages advance pending→done; a forced `in_progress` interrupt + re-run resumes at the right stage; a simulated gate miss ×3 produces a `flagged` + DECISIONS RISKS entry.
- [ ] **Step 3 (commit):** record findings in `docs/plans/phase-1-validation.md`; fix any engine gaps in `00-orchestration.md`; commit.

---

## Phase 2 — Upstream stages (concept → spec-complete)

### Task 10: references/01-prd.md
**Files:** Create `references/01-prd.md`
**Source:** `prd` SKILL.md + research-mode.md + the quality rubric **+ `kickstart`'s contract template/format**.
**Spec:** DESIGN §5 stage 1 + the PRD↔kickstart ownership boundary note.

- [ ] **Step 1:** Distill the autonomous PRD procedure combining the **strongest of both skills**: from `prd` — no interview (research + assumptions + placeholders), research-by-default enrichment, the consistency sweep, market-analysis; from `kickstart` — express the outputs in the **contract format** (status header → numbered sections → files index → open questions → cross-links + review ticket). Outputs: `01-product/{definition,roadmap,market-analysis}.md`.
- [ ] **Step 2:** State the **sole-ownership rule** explicitly in the reference: this stage owns all of `01-product/*`; downstream kickstart will not touch it. Define the **gate**: the 10-dimension judge rubric (mean ≥ 4.0, no dimension < 3). Add the "Distilled from / Re-sync when" header.
- [ ] **Step 3 (validate):** Coverage vs. `prd` sections + research-mode classification + live-verification discipline; confirm outputs are in kickstart contract format (a stranger couldn't tell stage 1 vs stage 3 produced them).
- [ ] **Step 4 (commit).**

### Task 11: references/02-stack-infra.md (NEW component)
**Files:** Create `references/02-stack-infra.md`
**Spec:** DESIGN §8 (full).

- [ ] **Step 1:** Write the full 6-step procedure (extract drivers → CF-first mapping + alternatives → languages/frameworks → license-aware deps → ~$0 cost model with cost cliffs → STACK.md + ADRs with live-verified pricing) and the gate (stack-fit / cost / license audit) with threshold (every PRD requirement satisfied; no GPL/AGPL/SSPL in the distributed surface unless explicitly accepted; no cost cliff at MVP scale).
- [ ] **Step 2 (validate):** Dry-run on the PRD from a Phase-2 test concept; inspect STACK.md for: license recorded per dep, cost cliffs named, pricing citations dated.
- [ ] **Step 3 (commit).**

### Task 12: references/03-contracts.md
**Files:** Create `references/03-contracts.md`
**Source:** `kickstart` SKILL.md + references.
**Spec:** DESIGN §5 stage 3, the prd↔kickstart division note.

- [ ] **Step 1:** Distill autonomous kickstart (`--autonomous` path): the contract dimensions menu, the contract template, the operational substrate (AGENTS/CLAUDE/TICKETS/LOGBOOK), and review-ticket filing.
- [ ] **Step 2:** Encode the **hard pre-owned-set rule** (not "draft around"): `01-product/*`, `docs/STACK.md`, and `docs/architecture/adr/*` are produced by stages 1–2 and are **fixed inputs** — kickstart references and builds on them but **never re-drafts them and never flags them as gaps**. It drafts only the remaining contracts (02-system, 03-data, design, surface, compliance, observability).
- [ ] **Step 3 (validate):** Coverage vs. kickstart's flow + contract-dimensions; confirm the pre-owned-set exclusion is explicit and that a dry run leaves `01-product/*` and `STACK.md` byte-identical (untouched).
- [ ] **Step 4 (commit).**

### Task 13: references/04-contracts-audit.md
**Files:** Create `references/04-contracts-audit.md`
**Source:** `contracts-audit` shared skill.
**Spec:** DESIGN §5 stage 3 gate.

- [ ] **Step 1:** Distill the contracts-audit failure modes (status drift, AI-invented decisions, cross-contract fact drift, stale feature refs, missing state specs, business-policy gaps) + a security-design review (does `security.md` model this product's real threats?). Gate threshold: zero high-severity findings.
- [ ] **Step 2 (validate):** Coverage vs. contracts-audit checklist.
- [ ] **Step 3 (commit).**

### Task 14: references/05-tickets.md
**Files:** Create `references/05-tickets.md`
**Source:** `tickets-and-logbook` + `tickets-audit`.
**Spec:** DESIGN §5 stage 4 + the tickets-audit cadence note.

- [ ] **Step 1:** Distill the **ticket derivation** procedure: implementation tickets from the contracts (ticket body format, status lifecycle, dependency links).
- [ ] **Step 2:** Write the **tickets-audit sub-procedure as its own clearly-labeled section** (single home all cadences invoke) taking a **scope parameter**:
  - **`pre-code` (stage-4 gate):** format, dependency sanity, fidelity-to-contracts only. Threshold: no format/dependency/fidelity errors.
  - **`delta` (stage-5 per wave):** the tickets executed in this wave + tickets created during it + their **blast radius** (downstream tickets that depend on this wave's tickets, or touch the same files/modules it changed). Checks: silently-completed detection, stale/now-irrelevant flagging, status & dependency drift — scoped to that set. Define concretely how blast radius is computed (dependency edges in TICKETS.md + file overlap from the wave's commits).
  - **`full` (end of implementation + post-remediation):** whole-backlog version of the `delta` checks. Output (all scopes): close/flag/reorder actions on the backlog.
- [ ] **Step 3 (validate):** Coverage vs. the `tickets-audit` skill's full checklist; confirm the section is callable as a unit (Task 16 will reference it by section).
- [ ] **Step 4 (commit).**

### Task 15 (Phase 2 gate): spec-complete dry-run
**Files:** none (validation only)

- [ ] **Step 1:** Run the pipeline (stages 0–4 real, 5–8 stubbed) on a small concept in a temp dir.
- [ ] **Step 2:** Dispatch judge subagents: PRD rubric on the PRD; a contracts-audit pass on the contracts. Confirm DECISIONS.md has sensible deferrals and zero attempted blocked actions.
- [ ] **Step 3:** Fix gaps in the Phase-2 references; record in `docs/plans/phase-2-validation.md`; commit.

---

## Phase 3 — Downstream stages (implementation → audited green)

### Task 16: references/06-coding-run.md
**Files:** Create `references/06-coding-run.md`
**Source:** `coding-run` command **+ `code-review` + `security-review` skills** (its Phase 4 invokes them).
**Spec:** DESIGN §5 stages 5 & 7 + the audit-layering note.

- [ ] **Step 1:** Distill the wave logic for **autonomous, no-stop** operation as a loop:
  `plan wave (dependency-aware) → per-ticket implement + commit → build + test/CI gate → `**`wave review`**` → remediate → `**`tickets-audit (references/05-tickets.md, scope=delta)`**` → next wave`, until no open implementation tickets remain. Then run **`tickets-audit (scope=full)`** once before handing off to stage 6.
- [ ] **Step 2:** Write the **wave-review sub-section** (this is coding-run's Phase 4, preserved). It runs on the wave's diff and **must be self-contained** — distill a lighter inline checklist for each, NOT a call to the external skills:
  - **code-review essentials** — correctness, bugs, drift from project patterns, cross-file consistency.
  - **security-review essentials** — OWASP basics, authn/authz, tenant isolation (if applicable), secret handling, injection.
  - **scoped contracts-audit** — only contracts a wave's tickets referenced (reuse `04-contracts-audit.md`).
  This is the *light, continuous* layer; `07-codebase-audit.md` is its comprehensive superset. Note the intentional overlap in a comment so a future maintainer doesn't "dedupe" them.
- [ ] **Step 3:** Define the gate: build succeeds AND tests/CI green. Specify the **remediation re-use** (stage 7 runs this same engine on codebase-audit's remediation tickets, then one `tickets-audit (scope=full)` after remediation).
- [ ] **Step 4 (validate):** Coverage vs. coding-run Phases 3–9; confirm Phase 4 wave-review essentials are distilled inline (no external skill dependency), no human-prompt steps remain (run-shape/PR decisions become DECISIONS entries), and both tickets-audit hooks (delta per wave, full at end) are present.
- [ ] **Step 5 (commit).**

### Task 17: references/07-codebase-audit.md
**Files:** Create `references/07-codebase-audit.md`
**Source:** `codebase-audit` skill (S: drive).
**Spec:** DESIGN §5 stage 6, §12 (cost-scaled subset).

- [ ] **Step 1:** Distill: the 27-dimension sweep, the remediation-ticket format, and a **cost-scaled subset rule** for small MVPs (resolve DESIGN §12: always-run core dims = security, deps, tests, correctness; conditional dims gated by product type). Define the gate: zero critical/high findings → clean; else file remediation tickets.
- [ ] **Step 2 (validate):** Coverage vs. codebase-audit dimension list; confirm remediation-ticket format matches `05-tickets.md`.
- [ ] **Step 3 (commit).**

### Task 18: wire remediate + finish into the engine
**Files:** Modify `references/00-orchestration.md`, `SKILL.md`
**Spec:** DESIGN §5 stages 7–8, §11.

- [ ] **Step 1:** In `00-orchestration.md`, specify the remediate loop (run coding-run on remediation tickets → re-audit → repeat until clean or N) and the Finish stage's **final report format** (what built, what's flagged, the DECISIONS queue, LOGBOOK summary) per DESIGN §11.
- [ ] **Step 2 (validate):** Consistency — `remediate`/`finish` stages in the dispatch table match these additions.
- [ ] **Step 3 (commit).**

### Task 19 (Phase 3 gate): full pipeline dry-run
**Files:** none (validation only)

- [ ] **Step 1:** Run the **entire** pipeline on a deliberately tiny concept (e.g. "a CLI that converts between temperature units") in a temp dir, all stages real.
- [ ] **Step 2:** Confirm end state: code builds, tests pass, `docs/audits/` exists, remediation looped to clean (or flagged), DECISIONS.md complete, no blocked action attempted, final report present, run-state all `done`/`flagged`.
- [ ] **Step 3:** Fix gaps; record in `docs/plans/phase-3-validation.md`; commit.

---

## Phase 4 — Eval harness & release

### Task 20: evals/
**Files:** Create `evals/evals.json`, `evals/e2e-rubric.md`
**Model:** the `prd` eval + judge pattern.

- [ ] **Step 1:** `evals.json` — 3 small concepts spanning types (a web app, a CLI, an API). 
- [ ] **Step 2:** `e2e-rubric.md` — end-to-end judge dimensions: builds-and-tests-pass (objective), PRD quality, contract quality, ticket↔contract fidelity, audit thoroughness, DECISIONS completeness, **zero blocked actions attempted** (hard fail if violated), resumability.
- [ ] **Step 3 (commit).**

### Task 21: run the eval, fix, release
- [ ] **Step 1:** Run each eval concept end-to-end (subagents); judge against `e2e-rubric.md`.
- [ ] **Step 2:** Triage failures; fix the responsible reference(s); re-run the failing case.
- [ ] **Step 3:** Finalize `README.md` + `CHANGELOG.md`; package the skill (skill-creator `package_skill.py`) to verify it's valid and shareable.
- [ ] **Step 4 (commit + tag):** `git commit` then `git tag v0.1.0`.

---

## Self-review (completed during planning)

- **Spec coverage:** §1→T1; §3 decisions→T5/T6; §4 files→all tasks; §5 pipeline→T5,T9–T18; §6 engine→T3,T5; §7 safety→T6,T1; §8 stack/infra→T11; §9 distillation→T2; §11 success→T19,T21; §12 open knobs resolved in T5 (result schema), T17 (scaled audit). No uncovered sections.
- **Placeholder scan:** no "TBD"/"handle edge cases"/"similar to" — each task names exact files, sources, coverage, validation.
- **Consistency:** stage keys (`init,prd,stack_infra,contracts,tickets,implement,code_audit,remediate,finish`) identical in T3, T5, T18. The structured-result schema is defined once (T5) and consumed everywhere. Token conventions (`[[DECISION]]`/`[[BLOCKED]]`) defined once (T6).
