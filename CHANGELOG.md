# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/); this project uses semantic versioning.

## [Unreleased]

## [0.1.0] - 2026-05-30

### Added
- Initial release: the `one-shot` orchestration skill.
- Self-contained pipeline: concept → PRD → stack/infra/vendors → contracts → design (conditional) →
  tickets → implementation → codebase audit → remediation, run unattended and resumable.
- Conditional Design stage (UI projects): aesthetic direction + design system + UX flows, gated by a
  design/UX review — so autonomous runs don't ship generic-looking UIs.
- Vendor-neutral selection: third-party vendors chosen on merit (fit → cost → ease) with an optional
  preferences input and ports/adapters abstraction — no baked-in favoritism.
- Subagent-driven engine with `.one-shot/run-state.json` for resume.
- Safety/deferral model: `[[DECISION]]` placeholders and `[[BLOCKED]]` queue, logged to
  `DECISIONS.md`; never creates accounts, spends money, handles secrets, or deploys.
- Layered verification: PRD judge, stack/cost/license audit, contracts-audit, tickets-audit
  (pre-code / delta-per-wave / full), per-wave code + security review, and a 27-dimension
  codebase audit.
