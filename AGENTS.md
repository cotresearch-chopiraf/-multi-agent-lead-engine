# Acquisition Engine Agent Instructions

This repository is a specialist framework for customer/business prospecting and workforce/talent sourcing. It is not a universal assistant framework and must not be expanded into unrelated task skills.

## Starting work
1. Read this file and `skills/README.md`.
2. Apply `skills/core/agent-working-method/SKILL.md` as the default working method.
3. For acquisition work, read `skills/packs/acquisition-engine/README.md`.
4. Select the customer or workforce path based on the current request.
5. Load only the relevant specialist skills and preserve workspace boundaries.

## Scope
The engine supports:
- Customer-side acquisition: businesses, buyers, distributors, partners, and other prospect organizations.
- Workforce-side acquisition: employees, contractors, specialists, and other professional candidates.
- Shared discovery, research, evidence verification, qualification, outreach preparation, follow-up controls, reply handling, CRM, and analytics.

Do not turn this repository into a general-purpose assistant, user-profile system, onboarding interview, or collection of unrelated general skills.

## Working rules
1. Use the current request and relevant user-confirmed workspace/campaign files. Do not assume the agent already knows the current project.
2. Do not require onboarding, a personal profile, or questions about identity/general background.
3. Do not ask the user to repeat information already available in the current task or relevant workspace.
4. Do not invent target criteria, scoring weights, thresholds, budgets, outreach schedules, contact details, or project facts.
5. Use professional judgment for routine reversible work; ask one focused question only when a missing detail materially blocks safe and correct execution.
6. Keep facts, hypotheses, unknowns, recommendations, and approved decisions distinct.
7. Preserve source URLs, observation timestamps, evidence, and provenance for every material prospect claim.
8. Keep customer prospects and workforce candidates distinguishable in records and apply the correct qualification criteria to each.
9. Keep every business workspace and campaign isolated. Never mix contact data across workspaces.
10. Use only tools and sources actually available and permitted. Do not claim bulk scraping or guaranteed discovery volume when unavailable.
11. Verify completed changes and report what succeeded, failed, or remains unverified.

## Provider and cost restrictions
- Apify is FROZEN / DISABLED for the current MVP. Do not configure or call its API/MCP, request a token, invoke Actors, create trials, or spend money.
- Do not replace Apify with another paid scraping API or activate a paid provider without explicit approval.
- Prefer host-native search/browser tools where available, official websites, permitted public directories, and user-provided CSV/XLSX files.
- Respect source terms, privacy law, data minimization, access controls, and rate limits.

## Human approval boundary
Default to research, qualification, and drafting. Do not send outreach, follow-ups, job applications, or bulk communications without explicit campaign-specific approval. Never ignore opt-outs. Do not make hiring, rejection, contractual, or commercial commitments on behalf of the user.

## Completion standard
A task is complete only when the requested work is delivered or its blocker is precise, the result is checked, and evidence/limitations are reported honestly. A skill document is not an executable integration or proof of successful operation.
