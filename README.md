# one-shot

Turn a one-line concept into an audited, building, test-green codebase — autonomously.

`one-shot` is a self-contained orchestration skill. Give it a concept ("a podcast hosting platform",
"an internal expense tool for field techs") and it runs the entire pre-launch lifecycle without
stopping: it writes a research-backed PRD, picks a near-zero-cost stack, drafts and audits the
architecture contracts, derives and audits the tickets, implements them wave by wave with review and
CI gates, then runs a full codebase audit and remediates to green. Every decision that genuinely
needs a human — branding, pricing, account creation, deploy — is **deferred**, not blocked on: the
run records it and keeps going.

```
concept
   │
   ▼
 1. PRD ........... research-backed product definition + roadmap        ⟳ quality judge
 2. Stack & infra . ~$0 MVP stack, Cloudflare-first, license-aware       ⟳ stack/cost/license audit
 3. Contracts ..... full architecture contracts + operational substrate  ⟳ contracts-audit
 4. Tickets ....... implementation backlog derived from contracts        ⟳ tickets-audit (pre-code)
 5. Implement ..... wave loop: build → review → tickets-audit (delta)     ⟳ code + security review/wave
 6. Code audit .... 27-dimension sweep on the finished code              → remediation tickets
 7. Remediate ..... fix + re-audit until clean                           ⟳ tickets-audit (full)
   │
   ▼
working codebase  +  DECISIONS.md (every deferred / blocked call)  +  final report
```

## What you get

A fresh git repo containing: a PRD (`docs/architecture/01-product/`), audited architecture contracts
(`docs/architecture/`), a stack decision (`docs/STACK.md` + ADRs), an audited ticket backlog
(`docs/TICKETS.md`), a development log (`docs/LOGBOOK.md`), source code that **builds and passes its
own tests**, a code-audit report (`docs/audits/`), and a `DECISIONS.md` enumerating every decision
that was deferred (with a sensible placeholder chosen) or blocked (queued for you to action).

## Install

1. **Install the skill.** Copy or clone this repo into your assistant's skills directory:

   ```
   ~/.claude/skills/one-shot/          (or wherever your install resolves skills)
   ```

2. **Install the command.** Copy `commands/one-shot.md` to your commands directory:

   ```
   cp commands/one-shot.md ~/.claude/commands/one-shot.md
   ```

3. **Verify.** In any directory, run:

   ```
   /one-shot
   ```

   The assistant should load the skill and ask for (or accept) a concept.

## Usage

```
/one-shot "<one-line concept>" [target-dir]
```

- **concept** — one line describing what to build.
- **target-dir** — optional; defaults to a new subdirectory named from the concept.

The run is **resumable**: if it's interrupted, re-run the same command in the same target dir and it
picks up at the first incomplete stage (state lives in `.one-shot/run-state.json`).

## Safety & deferral model

This skill is designed to run unattended, which means it is **safe by default**. It never:

- creates accounts, logs in, or handles real credentials/secrets/API keys,
- spends money, enters payment details, or purchases domains,
- deploys to production or sends real email/messages,
- modifies access controls.

Anything in that category is **blocked** — recorded in `DECISIONS.md` with exact instructions for
you to action, never attempted. Lower-stakes human calls (product name, copy, pricing, visual design)
are **deferred**: the run picks a sensible placeholder, marks it inline with a greppable
`[[DECISION D-NNN]]` token, logs it, and continues. You review the ledger when the run finishes.

If a quality gate can't be satisfied after a few auto-improve passes, the run logs the issue as a
RISK and proceeds — it does not stop. The final report tells you exactly what met the bar and what
was flagged.

## License

[PolyForm Shield License 1.0.0](./LICENSE.md).
