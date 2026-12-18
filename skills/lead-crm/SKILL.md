---
name: lead-crm
description: Maintain a deduplicated, auditable lead record and sales lifecycle across campaigns.
version: 0.1.0
mode: portable
---

# Lead CRM

## Purpose
Provide a portable record model and lifecycle for leads, activities, tasks, and opportunities.

## Inputs
- Lead records conforming to schemas/lead.schema.json.
- Workspace and campaign identifiers.
- Activity events and user decisions.

## Workflow
1. Validate workspace/campaign ownership before writes.
2. Normalize identifiers and detect duplicates using domain, email, and phone.
3. Merge duplicates conservatively while preserving all source evidence and activity history.
4. Update status only when supported by an event or human decision.
5. Record owner, next action, due date, and audit timestamp.
6. Keep suppression and deletion requests synchronized across workspace records.

## Output
Updated lead records, activity timeline, deduplication report, and task queue.

## Guardrails
- Never merge across workspaces without explicit approval.
- Never overwrite source evidence or erase opt-out history.
- Limit access to contact-level data by role.

## Acceptance checks
- [ ] Every record has workspace and campaign IDs.
- [ ] Changes are auditable.
- [ ] Duplicates retain provenance.
