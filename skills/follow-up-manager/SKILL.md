---
name: follow-up-manager
description: Manage respectful follow-up schedules and stop conditions for approved outreach.
version: 0.1.0
mode: portable
---

# Follow-up Manager

## Purpose
Recommend follow-up timing and stop rules for approved campaigns, without independently contacting prospects.

## Inputs
- Original message and send timestamp.
- Reply/bounce/opt-out state.
- Approved campaign follow-up policy.

## Workflow
1. Read the approved follow-up policy; if none exists, do not invent a schedule.
2. Check replies, bounces, opt-outs, and prior follow-up count.
3. Stop immediately for opt-out, negative response, or invalid address.
4. Prepare a follow-up draft only if allowed by policy and campaign approval.
5. Record due date and reason; route for review.

## Output
Follow-up queue with eligibility, stop reason, and draft where permitted.

## Guardrails
- Never follow up after opt-out or negative request.
- No automatic follow-up unless explicitly approved.
- Do not create urgency or claims that are not true.

## Acceptance checks
- [ ] Stop conditions are enforced.
- [ ] Every follow-up links to original outreach.
- [ ] Policy is explicit and versioned.
