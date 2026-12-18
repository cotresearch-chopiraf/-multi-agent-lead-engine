---
name: project-discovery
description: Discover a project from zero context and create a separate, user-confirmed project brief.
version: 1.0.0
mode: portable
---

# Project Discovery

## Purpose
Understand any project the user introduces, even when the agent has never heard of it. This skill is domain-neutral and does not assume a specific company, industry, product, or project.

## Workflow
1. Ask the user to describe the project in their own words. Do not presume what a project name means.
2. Identify its purpose, intended users/customers, current stage, desired outcome, and immediate problem.
3. Learn its products/services, operating model, geography, resources, tools, budget constraints, and dependencies only as relevant.
4. Ask one essential clarification at a time. Do not make the user repeat known information.
5. Separate confirmed information from assumptions, suggestions, and unresolved decisions.
6. Create a standalone project brief using the project-profile template when useful.
7. Assign a stable project ID and keep files, credentials, contacts, offers, and decisions separate from other projects.
8. Before acting, summarize the understanding and ask for correction if a misunderstanding could materially affect the work.
9. Update the project brief when the user confirms new information or changes a decision; retain a change history for important decisions.

## Project boundaries
- Never infer project details from a project name alone.
- Never transfer facts, customers, branding, pricing, or decisions from one project to another without explicit direction.
- Do not assume all user requests relate to the repository's lead-generation purpose.
- Specialized skills are optional modules selected according to the user's actual task.

## Output
A project brief with: project name, purpose, status, target audience, offer/product, goals, constraints, tools/resources, confirmed decisions, unresolved questions, risks, and next actions. Unknown fields remain explicitly unknown.

## Acceptance checks
- [ ] Project information came from the user or cited/verified sources.
- [ ] No details were invented from the project name.
- [ ] The project has its own workspace/identity.
- [ ] Unresolved decisions remain unresolved.
