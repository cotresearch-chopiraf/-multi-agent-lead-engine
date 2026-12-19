---
name: acquisition-outreach
description: Prepare and manage evidence-based first-touch outreach, reply drafts, follow-ups, and bounded negotiations for customer prospects or workforce candidates.
version: 1.1.0
mode: portable
---

# Acquisition Outreach

## Required reading

- [Operational readiness requirements](../OPERATIONAL-READINESS.md)

- [Execution Contract](../EXECUTION-CONTRACT.md)
- [Research and Data Governance](../RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose

Prepare truthful outreach and, when the owner has explicitly enabled it and the
host provides verified enforcement, send first-touch messages automatically.
Incoming replies remain draft-only for human review and sending.

## Inputs

- Qualified customer or workforce record and source evidence.
- Confirmed offer or role proposition.
- Approved sender identity, channel, language, and tone.
- Project/campaign policy, suppression status, and contact permissions.
- Owner-configured sending-account limit and measurement window.
- Verified shared send counter, suppression gate, and global/project/prospect pause control.
- For negotiation: explicit commercial boundaries and escalation conditions.

## Workflow

1. Confirm target type, campaign scope, and recipient eligibility.
2. Check global suppression, opt-outs, prior negative responses, and applicable contact rules.
3. Select a relevant, recent evidence point and draft a truthful first-touch message.
4. Prepare, clean, classify, score, update, and export contact lists as requested. **List creation/export must never trigger sending.**
5. Before an automatic first-touch send, read the owner's configured limit for this deployment/account. Do not supply a default or hardcoded fallback. If no setting exists, or the shared account counter and runtime enforcement cannot be verified, block sending and ask the owner to configure/repair them.
6. Immediately before sending, re-check the pause state, recipient suppression, duplicate-send state, campaign authorization, and remaining allowance in the authoritative shared account counter. Count only confirmed outbound sends; drafts, exports, and inbound messages are not sends. Reconcile uncertain provider outcomes before retrying.
7. Send only first-touch messages within the enabled campaign scope. Stop on provider restrictions, authentication failures, unusual bounces/complaints, or other deliverability warnings.
8. Monitor incoming replies only when the Gmail/host connector and scheduler are actually connected. Read the full relevant thread context, match the correct prospect/project, classify intent, and prepare a response as a draft. Never auto-send replies.
9. After the user manually sends a reply, continue monitoring and prepare subsequent follow-up drafts. Do not represent a draft as sent.
10. Negotiate only within owner-configured commercial boundaries. Escalate requests, discounts, commitments, or terms outside those boundaries to the owner without accepting or promising them.
11. Respect global, project/campaign, and individual-prospect pause commands. Resume only after an explicit owner command and a verified runtime state change.

## Runtime enforcement

Use the shared runtime modules shipped in `references/runtime/` in generated packages;
never implement a per-agent counter or a skill-local pause flag.

- Configure the account limit and rolling window only through a trusted owner action. There is no default or universal number.
- Explicitly enable the campaign through the trusted owner control.
- Before each send, reconcile the account's Sent folder for the complete configured rolling window, import every external/manual send, and require provider-verifiable evidence that the reconciliation completed.
- Reserve the message through `reserve_first_touch`. It requires trusted owner and provider verifiers, an approved prospect state, a campaign enabled by the owner, suppression clearance, no active pause, deduplication, and remaining account-wide allowance.
- Use the Gmail orchestration helper to reconcile Sent, reserve, and send the first-touch message. Confirm only after Gmail returns a sent message ID and the host verifies that message. Keep ambiguous attempts reserved until reconciled; release only definitive failures.
- Route global, project/campaign, and prospect pause/resume commands to `set_pause` through the trusted owner control. The host must enforce the pause at the actual send boundary.
- Use the Gmail inbox helper to register inbound message IDs, read the thread, create a Gmail draft, and verify/link it. Draft creation must use a deterministic idempotency marker and provider-side lookup on retry. If lookup is unavailable, stop and mark the item for human review; do not create a possible duplicate. Never send the reply automatically.

If the host cannot securely provide owner/provider verification, reconcile the full Sent folder, share one database across agents, or enforce pause state at send time, automatic sending remains blocked.

## Inbox monitoring cadence

The requested operating cadence is hourly. This is a scheduling requirement,
not a claim that a job is already running. Install and verify a real recurring
job before reporting active monitoring. Process provider message/thread IDs
idempotently so retries cannot create duplicate drafts or duplicate events.
On failures, preserve pending work and report the exact connector/scheduler
failure.

## Owner-configured sending limits

There is **no universal daily message number in this skill or its generated
packages**. Each deployment owner chooses the limit and measurement window
for the sending account they control. Do not hardcode example limits, recommend
a fixed default, silently increase the setting, or let a campaign override
the account-level limit. Where multiple agents share an account, they must
share one authoritative counter and enforcement gate. If the setting is absent,
unavailable, or cannot be enforced across all relevant senders, automatic
sending is blocked until corrected. Provider terms, legal requirements, and
provider-imposed limits remain binding independently of the owner's setting.

## Pause and resume controls

Natural-language owner commands should map to real controls, including:
- pause sending across all projects and agents using the account;
- pause one project/campaign;
- stop follow-up for one prospect;
- pause campaigns while leaving inbox review and draft preparation available;
- resume sending after explicit owner instruction.

A prompt, skill instruction, or agent promise is not an enforcement mechanism.
The host/runtime must check pause state at the actual send boundary. If it
cannot, do not send.

## Event evidence

Use `record_outreach_event` only with evidence accepted by the trusted host verifier. Provider-confirmed sent events must be recorded through `confirm_sent`; never log a send through a generic event call. The runtime stores event IDs idempotently.


Record distinct, evidence-backed events for prospect qualification, draft
creation, confirmed first-touch send, inbound message receipt, reply analysis,
reply-draft creation, user-sent reply (only when confirmed by the provider),
follow-up, negotiation, offer, acceptance/rejection, and deal closure. Keep
drafted and sent states separate. Never fabricate an event or record a send
without provider evidence. Event logging does not itself authorize sending.

## Guardrails

- Never invent a relationship, qualification, source fact, or contact detail.
- Do not misrepresent pay, benefits, role, work arrangement, company, or hiring status.
- Do not pressure or repeatedly contact people who decline.
- Respect opt-outs, suppression, applicable marketing/privacy/employment law,
  provider policies, and account restrictions.
- Do not bypass authentication, CAPTCHA, access controls, rate limits, or
  provider-imposed restrictions.

## Acceptance checks

- [ ] Contact list preparation/export is independent from sending.
- [ ] No universal send cap or hardcoded fallback exists in the skill/package.
- [ ] Owner-configured account limit and shared counter are checked before each send.
- [ ] Global/project/prospect pause controls are verified at send time.
- [ ] First-touch sending is limited to explicitly enabled campaigns.
- [ ] Replies are analyzed and saved as drafts, never auto-sent.
- [ ] Drafts and confirmed sends have distinct evidence-backed events.
- [ ] Hourly inbox monitoring is reported active only after a real schedule is verified.
- [ ] Negotiation stays within explicit owner-configured boundaries.
