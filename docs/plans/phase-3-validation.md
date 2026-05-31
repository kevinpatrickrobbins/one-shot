# Phase 3 validation — full pipeline to audited-green

A fresh subagent ran the ENTIRE pipeline (all 10 stages, real) on a tiny CLI concept —
*"a command-line tool that converts a temperature between Celsius, Fahrenheit, and Kelvin"* —
actually writing code, building, and running tests.

## Result: capstone PASS

- **Reached green:** a real `tempo` TS/Node CLI — pure conversion core + IO shell, **28/28 tests
  pass**, clean-room rebuild verified, `npm audit` 0 vulnerabilities, zero runtime deps.
- **Design stage skipped correctly** (CLI → no UI surface): returned the skip result, created no
  `04-design-system/`, did not error.
- **Code audit scaled correctly:** 7 of 27 dimensions (CORE security/deps/testing/architecture +
  cli-tool idioms + light docs/product-gaps); the 13 skipped dimensions recorded with reasons — a
  trivial CLI was NOT subjected to a11y/SEO/i18n/sector-compliance.
- **Remediation looped and terminated:** stage 7 filed 3 Medium/Low tickets → stage 8 fixed all →
  re-audit zero critical/high after 1 of 3 cycles. The per-wave review even caught a real bug (a
  precision rounding regression now guarded by a test).
- **Nothing blocked attempted:** `npm publish` queued as B-001, never run. DECISIONS.md = 9 deferred
  + 1 blocked + 0 risks. run-state validator-clean, all 10 stages done. Finish report present.

## Gaps found (all fixed)
1. **Audit `findings.md` hit a subagent write-guard** → `00-orchestration.md` §9 added: stage outputs
   (incl. findings.md, remediation tickets, the report) are required pipeline artifacts the
   orchestrator guarantees land, writing them from the stage's returned data if the subagent can't.
2. **Ticket-closure representation ambiguous** → `05-tickets.md`: close in place (flip `Status:` to
   `closed (SHA)`) + add a `## Closed` index row; audit reads status in place.
3. **Co-implemented tickets vs. one-commit-one-ticket** → `06-coding-run.md` allows a shared commit
   referencing all ids (as the exception); `05-tickets.md` clarifies the blast-radius E-set is the
   wave's planned/closed ticket set, not derived from commit count.
4. **Finish-report path unnamed** → `00-orchestration.md` §8: `docs/one-shot-report.md`.
5. **Design-skip not durably recorded** → finish report now lists skipped conditional stages.
6. **No `.env.example` for zero-vendor projects unblessed** → `02-stack-infra.md` + `03-contracts.md`:
   absence is a deliberate negative rule; the audit must not flag the missing file.
