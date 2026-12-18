---
name: analytics-engine
description: Measure lead-generation funnel, quality, cost, and conversion without vanity metrics.
version: 0.1.0
mode: portable
---

# Analytics Engine

## Purpose
Report funnel performance with clear denominators, time windows, and data quality caveats.

## Inputs
- Stage events and timestamps.
- Campaign spend/provider costs.
- Approved definitions for each metric.

## Workflow
1. Validate date range, workspace, campaign, and event completeness.
2. Count unique records at each lifecycle stage using consistent deduplication rules.
3. Calculate stage conversion rates with explicit denominators.
4. Report cost per discovered, qualified, replied, and converted lead where cost data exists.
5. Segment by source, geography, industry, and offer only when sample sizes are meaningful.
6. Flag missing tracking and avoid attributing sales without evidence.

## Output
A campaign report with funnel table, cost metrics, trend, caveats, and recommended experiments.

## Guardrails
- Never present illustrative data as actual results.
- Do not claim ROI without attributable revenue and cost.
- Avoid ranking tiny samples as conclusive.

## Acceptance checks
- [ ] Every metric has a definition and time window.
- [ ] Counts are deduplicated.
- [ ] Unknown spend/revenue is not treated as zero.
