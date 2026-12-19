---
name: professional-research
description: Enrich a workforce candidate record with verified, public, job-relevant professional evidence.
version: 1.0.0
mode: portable
---

# Professional Research

## Required reading

- [Execution Contract](references/EXECUTION-CONTRACT.md)
- [Research and Data Governance](references/RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Research a candidate's public professional background for a defined role without turning uncertain claims into facts or collecting irrelevant personal information.

## Inputs
- Candidate record and target role brief.
- Permitted public professional sources.
- Required evidence fields and retention rules.

## Workflow
1. Confirm that the candidate identity is sufficiently matched; otherwise mark identity uncertain.
2. Review public professional sources such as an official portfolio, public résumé, professional profile, published work, certifications, or employer biography where access is permitted.
3. Extract only role-relevant skills, experience, work samples, credentials, and professional achievements.
4. Record source URL, observation timestamp, exact claim supported, and verification status.
5. Separate candidate-stated information from independently corroborated evidence.
6. Note conflicting or outdated evidence and leave unresolved claims unknown.
7. Produce a concise role-specific evidence brief for human review.

## Output
Professional evidence brief with confirmed observations, candidate-stated claims, unknowns, contradictions, and source references.

## Guardrails
- No sensitive/protected traits or personal-life research.
- No inference of age, health, ethnicity, religion, family status, political views, or other protected characteristics.
- Do not infer competence from demographic proxies, school prestige alone, or unrelated social activity.
- Do not fabricate credentials, employment history, or portfolio content.
- Do not make hiring decisions.

## Acceptance checks
- [ ] Identity match is reliable or marked uncertain.
- [ ] Each material claim has a source and date.
- [ ] Job relevance is explicit.
- [ ] Candidate-stated and independently verified claims are distinguished.
