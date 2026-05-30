---
description: Autonomously take a one-line concept to an audited, building, test-green codebase — PRD, stack, contracts, tickets, implementation, code audit, and remediation in one unattended, resumable run. Defers every human-only decision to DECISIONS.md instead of stopping.
argument-hint: "<concept>" [target-dir]
---

# /one-shot

Invoke the **one-shot** skill to run the full concept→code pipeline.

## Arguments

Parse `$ARGUMENTS` as:
- **Argument 1** — the one-line concept (quoted). Required. If absent, ask the user for it.
- **Argument 2** — optional target directory. Default: a new subdirectory named from the concept
  slug.

## What to do

1. Load the `one-shot` skill (`SKILL.md`) and follow it.
2. If the target dir already has `.one-shot/run-state.json`, this is a **resume** — the engine
   re-enters at the first incomplete stage. Otherwise it starts a fresh run at Stage 0 (Init).
3. Run unattended to completion per `references/00-orchestration.md`. Do not pause for confirmation;
   human-only decisions are deferred or blocked-and-queued in `DECISIONS.md`.

## Reminder

Safe by default: never creates accounts, spends money, handles secrets, or deploys — those are
queued in `DECISIONS.md` for the user to action.
