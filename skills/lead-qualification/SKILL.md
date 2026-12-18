---
name: lead-qualification
description: Score and prioritize B2B leads using explicit, evidence-based campaign criteria.
version: 0.1.0
mode: portable
---

# Lead Qualification

## Purpose
Rank candidate companies against the campaign's ideal customer profile and offer fit, while explaining each score.

## Inputs
- Lead record and company research brief.
- Campaign qualification rubric with defined weights/thresholds.
- Disqualifiers and evidence requirements.

## Workflow
1. Read the campaign rubric; if weights or thresholds are missing, ask for approval rather than inventing them.
2. Evaluate each criterion using evidence and mark unsupported criteria unknown.
3. Apply hard disqualifiers before ranking.
4. Calculate the score only using the approved rubric; show criterion-level reasons.
5. Assign qualified, review, or rejected status according to approved thresholds.
6. Queue uncertain/high-value records for human review.

## Output
Score, decision, criterion-level evidence, unknowns, and recommended next action.

## Guardrails
- Never fabricate evidence to complete a score.
- Do not silently invent weights, floors, or exclusions.
- Do not equate high score with purchase intent.

## Acceptance checks
- [ ] Score is reproducible from the rubric.
- [ ] Every scored criterion has evidence.
- [ ] Unknowns and disqualifiers are visible.
