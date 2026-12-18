---
name: personalized-outreach
description: Draft relevant, evidence-based one-to-one B2B outreach for human review.
version: 0.1.0
mode: portable
---

# Personalized Outreach

## Purpose
Prepare concise messages that connect a verified business signal to a relevant offer. This skill drafts only.

## Inputs
- Qualified lead and company research evidence.
- Approved offer and sender identity.
- Permitted channel, language, and tone.

## Workflow
1. Confirm the lead is not suppressed and the campaign has a reviewed outreach basis.
2. Select one strong, recent, relevant evidence point.
3. Draft a concise message with honest identity, clear relevance, and a simple CTA.
4. Avoid pretending to have a relationship or implying unsupported familiarity.
5. Attach evidence references and flag uncertain personalization.
6. Submit the draft to human review.

## Output
Message draft, subject where relevant, evidence used, and review flags.

## Guardrails
- Never send messages from this skill.
- No deceptive subject lines, fake familiarity, or false claims.
- Respect opt-outs and applicable marketing/privacy requirements.

## Acceptance checks
- [ ] Personalization is supported by a source.
- [ ] Offer matches the prospect segment.
- [ ] Draft is approved by a human before use.
