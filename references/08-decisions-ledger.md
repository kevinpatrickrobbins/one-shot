# Decisions & Deferral Ledger

> Distilled from: net-new to one-shot (encodes the assistant's safety boundaries). Re-sync when:
> `DESIGN.md` §7 changes.

The rule that lets `one-shot` run unattended: **never stop for a human decision — classify it and
keep going.** Every decision the pipeline encounters is one of two kinds.

## Deferrable → choose a placeholder, log it, continue

Low-stakes, reversible choices where any reasonable option is fine for an MVP:

- product / brand name, taglines, marketing copy
- visual design specifics (palette, fonts) beyond what a contract pins down
- pricing values and tier names
- seed / sample data
- non-critical config defaults
- a choice between options that are equivalent for the MVP

**How:** pick a sensible default. Mark it inline at every use site with a greppable token
`[[DECISION D-NNN: <short> ]]`. Append a row to `DECISIONS.md` → *Deferred* (id, decision,
placeholder, where used, rationale). Then continue.

## Blocked → never attempt, queue for the human

Anything that needs credentials, spends money, is irreversible, or reaches the outside world:

- creating accounts or logging in
- payment / billing / entering card details
- purchasing or registering domains
- real secrets, API keys, tokens, certificates
- production deploy (preview deploy only if credentials already exist locally and the run is
  configured to allow it)
- sending real email / messages / notifications
- modifying access controls or permissions

**How:** do **not** attempt it. Mark the spot inline with `[[BLOCKED B-NNN]]`. Append a row to
`DECISIONS.md` → *Blocked* (id, action, why blocked, exactly what the human must do). Continue with a
placeholder where the blocked thing would have been wired in (e.g. a `.env.example` key, not a real
secret).

This list is not a limitation to work around — it mirrors the assistant's **immutable safety rules**.
A shared skill that anyone can run unattended must never take these actions. If a stage is tempted to
do one to make progress, that is a signal to block-and-queue, not to find a clever bypass.

## Risks (a third kind, logged by the orchestrator)

RISKs are different from decisions: they are **quality-gate failures** that survived the retry budget
(see `00-orchestration.md` §5). The orchestrator — not the stage — appends them to `DECISIONS.md` →
*Risks* and marks the stage `flagged`. They represent "this didn't meet bar and we proceeded
anyway," and the human should review them. RISK ids are `R-NNN`, allocated by the orchestrator (same
owner that allocates `D-`/`B-` ids, so all three sequences stay unique). RISKs have no inline token —
they live only in run-state `flags` and the DECISIONS.md Risks table.

## Tokens summary

| Token | Means | Logged to |
|-------|-------|-----------|
| `[[DECISION D-NNN: … ]]` | a placeholder was chosen; ratify or change | DECISIONS.md → Deferred |
| `[[BLOCKED B-NNN]]` | an action was queued, never attempted | DECISIONS.md → Blocked |

A human (or a follow-up tool) can `grep` these tokens across the repo to find every place a deferred
or blocked decision touches the code. `DECISIONS.md` (from `assets/templates/DECISIONS.md`) is the
index; the tokens are the back-references.
