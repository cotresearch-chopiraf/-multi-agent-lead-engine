---
name: acquisition-analytics
description: Measure customer and workforce acquisition funnels with clear definitions and separate denominators.
version: 1.1.0
mode: portable
---

# Acquisition Analytics

## Required reading

- [Execution Contract](../EXECUTION-CONTRACT.md)
- [Research and Data Governance](../RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Report acquisition performance for customer or workforce campaigns without combining unlike funnels or inventing results.

## Workflow
1. Validate workspace, campaign, target_type, date range, and event completeness.
2. Count unique records by lifecycle stage using consistent deduplication.
3. Calculate stage conversion rates only when timestamped lifecycle events provide valid numerators and denominators.
4. For customer campaigns, report qualified prospects, replies, meetings/opportunities, and attributable conversions where tracked.
5. For workforce campaigns, report sourced candidates, evidence-reviewed candidates, qualified candidates, candidate replies, interviews, offers, and hires only where tracked.
6. Report source coverage, unknown fields, response time, and process bottlenecks.
7. Report costs only when actual cost records exist; do not assume unknown cost is zero.
8. Compare campaigns only when definitions, time windows, and sample sizes are comparable.
9. When Python is available, run the bundled `references/runtime/acquisition_runtime.py analytics <records.json> --output <report.json>` in native packages, or `runtime/acquisition_runtime.py` in the universal package/repository checkout. This is descriptive, not a conversion or ROI report.

## Runtime availability

The validator and controls runtime are bundled inside generated native skill packages under `references/runtime/`. They are also available under `runtime/` in a repository checkout and the universal package. If Python execution or shared persistent storage is unavailable, disclose that limitation and do not claim enforced lifecycle or suppression.

## Output
Target-specific funnel table, definitions, denominators, trend, source breakdown, data gaps, and recommended experiments.

## Guardrails
- Never mix customer and workforce counts into one conversion rate.
- Never present sample/example records as actual performance.
- Do not claim ROI without attributable revenue and costs.
- Do not infer hiring success from shortlist volume alone.
- Do not call status counts conversion rates without lifecycle event history.

## Acceptance checks
- [ ] Target type and reporting window are explicit.
- [ ] Metrics have definitions and denominators.
- [ ] Counts are deduplicated and traceable.
- [ ] Unknown costs/revenue remain unknown.
