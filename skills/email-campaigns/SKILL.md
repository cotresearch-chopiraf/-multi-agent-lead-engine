---
name: email-campaigns
description: Prepare controlled email campaign plans and drafts with explicit approval gates.
version: 0.1.0
mode: portable
---

# Email Campaigns

## Purpose
Organize reviewed email drafts into a compliant campaign plan. Sending is disabled unless separately authorized.

## Inputs
- Campaign brief, eligible lead list, approved message version.
- Sender identity and configured email provider.
- Compliance basis, suppression list, and volume limits.

## Workflow
1. Validate sender identity, audience eligibility, suppression list, and outreach basis.
2. Check provider terms, sending limits, authentication, and local legal requirements.
3. Prepare a small internal test plan using only the user's own addresses.
4. Present audience size, content, timing, provider, and estimated cost for approval.
5. Do not send until explicit approval names the campaign, channel, audience, and schedule.
6. Log provider response and update delivery status only when confirmed.

## Output
Campaign plan, reviewed audience, message version, approval record, and delivery report if authorized.

## Guardrails
- Default send_enabled=false.
- Never send bulk email without explicit campaign-specific approval.
- Do not use account rotation or identity changes to evade provider limits.

## Acceptance checks
- [ ] Suppression list applied.
- [ ] Approval is explicit and scoped.
- [ ] Sent status is based on provider confirmation.
