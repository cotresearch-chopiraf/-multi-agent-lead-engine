# Skill Catalog

These are portable Markdown skill specifications. They are not automatically installed executable skills. Read the root `AGENTS.md`, then load only the skills relevant to the user's current task.

## Core assistant skills
| Skill | Use |
|---|---|
| [user-onboarding](user-onboarding/SKILL.md) | Learn about a new user progressively without assuming prior context |
| [project-discovery](project-discovery/SKILL.md) | Discover and document each user-introduced project independently |
| [knowledge-manager](knowledge-manager/SKILL.md) | Maintain verified user/project knowledge, decisions, and open questions |

## Lead-generation skills
| Skill | Use |
|---|---|
| [lead-discovery](lead-discovery/SKILL.md) | Plan and collect candidate business records from approved sources |
| [google-maps-prospecting](google-maps-prospecting/SKILL.md) | Research business listings without requiring paid scraping APIs |
| [company-research](company-research/SKILL.md) | Evidence-based company enrichment |
| [email-verification](email-verification/SKILL.md) | Technical email validation |
| [lead-qualification](lead-qualification/SKILL.md) | Evidence-backed fit scoring |
| [offer-builder](offer-builder/SKILL.md) | Segment-specific commercial offer |
| [personalized-outreach](personalized-outreach/SKILL.md) | Draft individualized messages |
| [email-campaigns](email-campaigns/SKILL.md) | Campaign preparation and approval gates |
| [follow-up-manager](follow-up-manager/SKILL.md) | Follow-up queue and stop conditions |
| [reply-classifier](reply-classifier/SKILL.md) | Classify inbound replies |
| [lead-crm](lead-crm/SKILL.md) | Deduplicated lifecycle and activity records |
| [analytics-engine](analytics-engine/SKILL.md) | Funnel, cost, and conversion reporting |

## How to use this catalog
- For a new user with no verified profile, begin with `user-onboarding`.
- When a project is introduced, use `project-discovery`; do not invent missing project details.
- For lead-generation work, load the relevant lead-generation skills in addition to the core skills.
- Do not load every skill for every task. Select only what is relevant.
- Keep each project/workspace separate.

## Skill maturity
All skills are portable instruction specifications. They are not, by themselves, executable integrations or proof of native installation. Mark a skill production-ready only after adding tests/fixtures and validating it with the intended agent and providers.
