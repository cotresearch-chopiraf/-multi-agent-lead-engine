---
name: google-maps-prospecting
description: Research business listings using agent-native or manual methods without requiring paid scraping APIs.
version: 0.2.0
mode: portable
---

# Google Maps Prospecting

## Purpose
Find relevant business candidates for a defined B2B campaign using permitted, currently available research methods. The MVP must not require Apify or any paid scraping API.

## Inputs
- Campaign geography and business category/queries.
- Agent-native web search/browser capability, user-provided list, or permitted manual source.
- Collection cap and fields required.

## Workflow
1. Check the workspace configuration. If Apify is frozen, do not request an Apify token, invoke an Apify actor, or recommend a paid replacement.
2. Use only the selected agent's already-available search/browser tools, official business websites, permitted public directories, or user-provided files.
3. If the agent has no suitable search/browser capability, explain the limitation and offer a manual CSV import workflow; do not pretend that a search was performed.
4. Review the source's terms and applicable privacy requirements before collection. Do not automate access where prohibited.
5. Search narrowly by business category and geography; capture only necessary business-level fields and preserve source URL and observation timestamp.
6. Normalize and deduplicate records, retaining all provenance.
7. Pass candidates to company research and qualification.

## Output
A normalized candidate list and source manifest including method, query, time, record count, and limitations. Clearly distinguish searched records from manually supplied records.

## Guardrails
- No paid API or scraping provider in the MVP.
- No CAPTCHA/access-control bypass or evasion of source limits.
- Public listing data does not itself establish permission for marketing contact.
- Never invent contact details or claim guaranteed lead volumes.

## Acceptance checks
- [ ] No Apify token or paid API is required.
- [ ] Source/method and timestamp are retained.
- [ ] The agent reports when native discovery tools are unavailable.
- [ ] Source restrictions and opt-out requirements are respected.


## Context independence
This skill may be used by an agent that has never spoken with this user. Do not assume prior conversations, user identity, business details, project requirements, approved offers, target markets, budgets, or decisions. Obtain these from the current conversation or the relevant user-confirmed project/workspace files. If required information is missing, ask one essential question or mark it unknown. Never fill gaps using examples or assumptions.
