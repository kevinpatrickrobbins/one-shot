# Maintenance

`one-shot` is **self-contained**: at runtime it depends on no other skills. Its `references/` files
are *distilled* from a set of source skills the author maintains separately. When a source skill
improves, the corresponding reference here should be re-synced by hand — this file is the map for
doing that.

## Re-sync map

| Reference | Distilled from | Re-sync when |
|-----------|----------------|--------------|
| `references/01-prd.md` | the `prd` skill (SKILL.md + research-mode.md + quality rubric) **+ `kickstart`'s contract template/format** | prd or kickstart format changes |
| `references/02-stack-infra.md` | **net-new** (may borrow from a `stack-fit-audit` skill) | — |
| `references/03-contracts.md` | the `kickstart` skill (contract template, contract dimensions, bootstrap files) | kickstart changes |
| `references/04-contracts-audit.md` | the `contracts-audit` skill | contracts-audit changes |
| `references/05-tickets.md` | `tickets-and-logbook` + `tickets-audit` | either changes |
| `references/06-coding-run.md` | the `coding-run` command **+ `code-review` + `security-review`** (wave-review essentials distilled inline) | coding-run, code-review, or security-review change |
| `references/07-codebase-audit.md` | the `codebase-audit` skill | codebase-audit changes |
| `references/00-orchestration.md`, `08-decisions-ledger.md` | net-new to this skill | — |

## How to re-sync

1. Read the current source skill.
2. Diff its load-bearing items against the matching reference here.
3. Update the reference, preserving one-shot's adaptations (autonomous/no-stop operation,
   the deferral ledger, the scope parameters on audits).
4. Bump `VERSION` and add a `CHANGELOG.md` entry.

## Design docs

- `DESIGN.md` — the spec (architecture, decisions, pipeline, safety model).
- `docs/plans/` — the phased implementation plan and per-phase validation notes.
