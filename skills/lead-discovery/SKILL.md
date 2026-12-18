---
name: lead-discovery
description: Plan and run compliant discovery of relevant B2B companies from approved sources.
version: 0.1.0
mode: portable
---

# Lead Discovery

## Purpose
Turn a business profile and campaign brief into a traceable set of candidate companies. This skill coordinates source selection; it does not assume a particular search provider.

## Inputs
- Business profile and campaign brief.
- Target industries, geography, keywords, exclusions, and volume cap.
- Approved sources and source-use constraints.

## Workflow
1. Confirm the campaign belongs to the stated workspace and is in research_only mode.
2. Build a source plan listing each source, access method, terms review, likely fields, and limitations.
3. Search only approved sources and capture company-level facts with source URL and observed timestamp.
4. Normalize company names, domains, locations, and phone numbers; deduplicate without discarding source history.
5. Return candidates and a coverage report; mark missing fields unknown.

## Output
A list of candidate lead records conforming to schemas/lead.schema.json, plus a source/coverage report.

## Guardrails
- Do not treat a company listing as consent to market to it.
- Do not bypass access controls, CAPTCHA, robots restrictions, or rate limits.
- Do not claim a target volume is guaranteed.

## Acceptance checks
- [ ] Every candidate has at least one source and timestamp.
- [ ] Duplicates are merged with provenance retained.
- [ ] Excluded or uncertain records are clearly labeled.


## Context independence
This skill may be used by an agent that has never spoken with this user. Do not assume prior conversations, user identity, business details, project requirements, approved offers, target markets, budgets, or decisions. Obtain these from the current conversation or the relevant user-confirmed project/workspace files. If required information is missing, ask one essential question or mark it unknown. Never fill gaps using examples or assumptions.
