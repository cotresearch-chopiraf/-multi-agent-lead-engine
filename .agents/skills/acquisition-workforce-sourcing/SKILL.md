---
name: workforce-sourcing
description: Find professional candidates for a defined role using permitted public professional sources and job-related criteria.
version: 1.0.0
mode: portable
---

# Workforce Sourcing

## Required reading

- [Execution Contract](references/EXECUTION-CONTRACT.md)
- [Research and Data Governance](references/RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Discover potential employees, contractors, specialists, or other professional talent for a specific, user-confirmed role or capability need.

## Inputs
- Role or capability brief, including essential and preferred job-related requirements.
- Location, work arrangement, seniority, and language requirements where relevant.
- Approved public sources and available search/browser tools.
- Campaign limits, privacy rules, and contact policy.

## Workflow
1. Translate the role brief into observable, job-related search terms and essential criteria.
2. Build a source plan using official company/team pages, public professional portfolios, permitted directories, public professional profiles where access is allowed, and user-provided candidate lists.
3. Search using available host-native tools. If suitable search is unavailable, report the limitation; do not claim discovery or bulk scraping.
4. Capture only necessary professional information: public name or professional identifier, current/relevant role, skills, public work evidence, location if job-relevant, public professional contact channel, source URL, and observation date.
5. Record each claim separately as observed fact, candidate-stated claim, or inference. Link it to evidence.
6. Deduplicate cautiously using professional identifiers; do not merge people based on name alone.
7. Route records to professional research and job-related qualification.
8. Prepare candidate outreach drafts only after the campaign policy is reviewed.

## Output
A candidate list with professional evidence, source provenance, verification status, job-related match, unknowns, and review flags.

## Guardrails
- Use professional, role-relevant public information only.
- Do not collect or infer sensitive/protected characteristics or personal-life details.
- Do not use private personal contact data from unrelated sources.
- Do not bypass login walls, access controls, CAPTCHA, source terms, or rate limits.
- Publicly visible information is not consent to contact.
- Do not automatically contact, reject, shortlist conclusively, or make offers to candidates.
- Apify and paid scraping services remain disabled for the MVP.

## Acceptance checks
- [ ] The role brief is confirmed and criteria are job-related.
- [ ] Every candidate has source URL and observation timestamp.
- [ ] Unverified skills/claims are labeled as such.
- [ ] No sensitive traits or irrelevant personal details are used.
- [ ] Contact remains subject to campaign-specific human approval.
