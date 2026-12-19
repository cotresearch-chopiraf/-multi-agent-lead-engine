---
name: acquisition-outreach
description: Draft evidence-based outreach for customer prospects or workforce candidates while keeping sending disabled by default.
version: 1.0.0
mode: portable
---

# Acquisition Outreach

## Required reading

- [Execution Contract](../EXECUTION-CONTRACT.md)
- [Research and Data Governance](../RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Prepare relevant, truthful outreach drafts for the selected target type. This skill drafts; it does not send.

## Inputs
- Qualified customer or workforce record.
- Confirmed offer or role proposition.
- Approved sender identity, channel, language, and tone.
- Campaign policy, suppression status, and source evidence.

## Workflow
1. Confirm target type and eligibility for contact.
2. Check suppression, opt-out, prior negative response, and campaign-specific contact rules.
3. Select one relevant, recent evidence point.
4. For customers, connect the evidence to a truthful offer and clear CTA.
5. For candidates, describe the real role/opportunity, material conditions, and next step without exaggeration.
6. Draft concise, respectful communication and cite the evidence used.
7. Flag uncertain personalization and route the draft for human review.

## Output
Draft message, target type, channel, evidence used, review flags, and approval status.

## Guardrails
- Sending is disabled by default.
- Never claim a relationship or qualification that is not established.
- Do not misrepresent pay, benefits, role, work arrangement, company, or hiring status.
- Do not pressure or repeatedly contact people who decline.
- Respect opt-outs and applicable marketing, privacy, and employment rules.

## Acceptance checks
- [ ] Draft matches the correct target type.
- [ ] Material claims are supported.
- [ ] Suppression and prior response state are checked.
- [ ] No message is sent without explicit campaign-specific approval.


## Mandatory enforcement gate

Do not hand a recipient to a contact-ready queue unless the shared
the shared controls module gate returns no block reason for that exact channel.
The gate requires explicit human approval tied to the current campaign and
channel, checks durable global suppression, and fails closed when the shared
store is unavailable. A record marked opted_out/suppressed is never eligible.
This is separate from the user's approval to send a specific campaign.
