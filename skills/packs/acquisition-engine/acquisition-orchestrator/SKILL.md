---
name: acquisition-orchestrator
description: Coordinate customer prospecting and workforce sourcing through one evidence-backed acquisition lifecycle.
version: 1.0.0
mode: portable
---

# Acquisition Orchestrator

## Purpose
Coordinate a reusable acquisition workflow for customer-side prospects and workforce-side candidates across separate campaigns and workspaces.

## Required context
- Current workspace/project identifier.
- Campaign target type: `customer` or `workforce`.
- For customer campaigns: confirmed offer, ideal customer profile, geography, and exclusions.
- For workforce campaigns: confirmed role/capability, job-related requirements, geography/work mode, and exclusions.
- Available tools/sources and their permitted use.
- Approved qualification criteria and engagement policy.

If a required item is missing and materially blocks discovery or qualification, ask one focused question. Do not conduct general onboarding or request a user profile. Do not infer project details from repository examples.

## Workflow
1. Identify the target type and keep it explicit throughout the run.
2. Read only the relevant workspace and campaign files.
3. Create a source plan with source, access method, expected fields, terms/constraints, and limitations.
4. Discover organizations or professional candidates using only available, permitted sources.
5. Normalize records and preserve source URL, observation time, and evidence.
6. Enrich and verify records; unknown values remain unknown.
7. Apply the target-specific qualification rubric. Do not invent weights, thresholds, or disqualifiers.
8. Prepare recommended next actions and personalized drafts.
9. Route all external contact and consequential decisions through human approval.
10. Record lifecycle events in the correct target-specific pipeline.
11. Report discovered, researched, verified, qualified, reviewed, contacted (only if confirmed), replies, conversions, exclusions, and limitations.

## Target-specific boundaries
- Customer scoring measures commercial fit to the confirmed offer; it does not prove purchase intent.
- Workforce scoring uses only job-related requirements and evidence. Do not infer protected or sensitive traits, health, age, family status, religion, ethnicity, political views, or other irrelevant personal attributes.
- Do not rank candidates using proxies for protected traits.
- Never make final hiring, rejection, pricing, or contractual decisions on behalf of the user.

## Output
A run report containing campaign ID, target type, source manifest, record counts by lifecycle stage, evidence gaps, review queue, and next actions.

## Guardrails
- Apify and paid scraping APIs are disabled for the current MVP.
- No CAPTCHA/access-control bypass or rate-limit evasion.
- No invented facts, contact details, source evidence, or guaranteed volume.
- No messages are sent by this skill.
- Keep workspaces, target types, records, and source histories isolated.

## Acceptance checks
- [ ] Target type is explicit and unchanged.
- [ ] Every material claim has provenance or is marked unknown.
- [ ] Customer and workforce criteria are not mixed.
- [ ] No paid provider or unavailable tool is assumed.
- [ ] External contact remains behind explicit approval.
- [ ] Reported counts are traceable to records.
