---
name: target-qualification
description: Qualify customer prospects or workforce candidates using separate, explicit evidence-based rubrics.
version: 1.0.0
mode: portable
---

# Target Qualification

## Required reading

- [Execution Contract](references/EXECUTION-CONTRACT.md)
- [Research and Data Governance](references/RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Apply a transparent rubric to the selected acquisition target without mixing commercial fit with job suitability.

## Inputs
- Record with explicit `target_type`.
- Customer campaign rubric or workforce role rubric.
- Evidence and disqualifiers approved for that campaign.

## Workflow
1. Confirm target_type is `customer` or `workforce`.
2. Load only the matching rubric.
3. Evaluate each criterion from available evidence; unsupported criteria remain unknown.
4. Apply only explicit, approved disqualifiers and thresholds.
5. Explain criterion-level evidence, uncertainty, and counter-evidence.
6. Route borderline, ambiguous, or high-impact cases to human review.
7. Never calculate a score if weights or scoring rules are missing.

## Customer criteria
May include segment fit, service need evidence, geography, company size where relevant, buying role, and ability to serve. These measure prospect fit, not guaranteed intent.

## Workforce criteria
May include required skills, relevant experience, work samples, certifications where genuinely required, role location/work arrangement, and availability only when lawfully and voluntarily provided. Criteria must be job-related and consistently applied.

## Output
Target type, criterion-level assessment, approved score if calculable, unknowns, disqualifiers, confidence, and human-review recommendation.

## Guardrails
- Never invent weights, thresholds, exclusions, or evidence.
- Never use protected or sensitive traits or proxies in workforce evaluation.
- Never use a customer rubric for candidates or vice versa.
- Do not make final hiring, rejection, purchasing, or contractual decisions.

## Acceptance checks
- [ ] Correct target-specific rubric used.
- [ ] Every score is reproducible from approved criteria.
- [ ] Unknowns and counter-evidence are visible.
- [ ] High-impact decisions remain with a human.
