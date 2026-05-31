# Phase 2 validation — upstream stages (incl. Design stage + vendor model)

A fresh subagent ran stages 0→5 for real (init, prd, stack_infra, contracts, design, tickets) on a
UI concept — *"a web app for a small gym where members book classes and pay a monthly membership"* —
chosen to exercise both new systems. Stages 6–9 stubbed. 38 files produced; 3 web lookups (at cap).

## Result: strong PASS, 5 gaps found and fixed

**Worked as designed:**
- **Chaining 0→5** clean; all four gates passed (PRD 4.1 mean / no dim < 3; stack 8/8; contracts-audit
  0 HIGH; design 0 HIGH; pre-code tickets-audit clean).
- **Vendor neutrality real, not reflex:** payments = Stripe over Paddle/Lemon Squeezy on an actual
  tax-model argument (a single-domestic-gym doesn't need merchant-of-record); auth = `better-auth`
  self-hosted *beat the Clerk default* on $0/one-language fit; email = Resend over Postmark/SES. Each
  has a 2–3-candidate ADR + overridable `[[DECISION]]`; replaceable vendors behind ports
  (PaymentProvider/Mailer/AuthProvider); D1 deliberately not abstracted, with a recorded reason. All
  accounts/keys/secrets `[[BLOCKED]]`, never attempted; `.env.example` ships key names only.
- **Design stage fired and was distinctive:** "Chalk & Iron" — leaderboard numerals, ink + single
  lime, explicitly anti the wellness-SaaS look; two-layer token file with computed AA/AAA contrast;
  variant + compound component specs using semantic tokens only; all-states UX flows with
  discoverable entry points. Passed the boilerplate test.

## Gaps found (all fixed)
1. **STACK.md had no CSS-engine/styling slot** though the design stage reads it → added CSS-engine +
   UI-primitive-library rows to `02-stack-infra.md` §5.
2. **Product name not tokenized at its source** (flowed untokenized into 19 artifacts) → `01-prd.md`
   definition.md title now carries a `[[DECISION]]` token + a checklist item enforces it.
3. **Improve-loop vs. pre-owned files undefined** (the only reason `ownership_boundary_ok` was false)
   → `00-orchestration.md` §5 now states: a finding rooted in a pre-owned file is fixed only by
   re-dispatching its owning stage (or logged as a RISK); no downstream stage / improve loop edits
   another stage's files. Pre-owned files stay byte-identical unless their owner is re-dispatched.
4. **Severity-rubric tension** in contracts-audit → provenance findings (invented fact w/o token) are
   HIGH regardless of blast radius; the "drop a level" rule doesn't apply to them.
5. **Stale `(stage 8)` finish label** in `00-orchestration.md` §8 → corrected to stage 9 after the
   design-stage insertion.
