---
name: knowledge-manager
description: Maintain accurate, portable user and project knowledge across sessions and agents.
version: 1.0.0
mode: portable
---

# Knowledge Manager

## Purpose
Preserve useful knowledge so a future agent can continue work without pretending to remember conversations it cannot access.

## Knowledge layers
Maintain separate records for:
1. User profile: stable working preferences and user-confirmed background relevant to assistance.
2. Project profiles: independent facts, goals, constraints, and status for each project.
3. Decision register: approved decisions, rejected options, and unresolved questions.
4. Work log: completed actions, evidence, failures, and next steps.

## Rules
- Store only information available from the current conversation, user-provided files, verified connected sources, or explicit user confirmation.
- Record provenance and date/context where practical.
- Label each item as confirmed, preference, hypothesis, recommendation, or unresolved.
- Never turn an assistant suggestion into an approved user decision.
- Never merge information across projects without explicit direction.
- Preserve important historical decisions and record amendments rather than silently replacing them.
- Do not store passwords, API keys, authentication tokens, or unnecessary sensitive personal information.
- If persistent memory or file storage is unavailable, say so and provide a portable summary/file the user can retain.
- When a new agent starts, instruct it to read the relevant records; do not claim it knows the user merely because files exist.

## Suggested records
- `USER_PROFILE.md`
- `projects/<project-id>/PROJECT_PROFILE.md`
- `projects/<project-id>/DECISION_REGISTER.md`
- `projects/<project-id>/WORK_LOG.md`

Create these only when useful and with user-approved information. Do not populate them with invented examples presented as facts.

## Acceptance checks
- [ ] Every important fact has a source or confirmation.
- [ ] User and project knowledge are separate.
- [ ] Approved and unresolved decisions are clearly distinguished.
- [ ] No credentials or unnecessary sensitive details are stored.
