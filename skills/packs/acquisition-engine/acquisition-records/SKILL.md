---
name: acquisition-records
description: Maintain separate, deduplicated, auditable customer and workforce prospect pipelines.
version: 1.0.0
mode: portable
---

# Acquisition Records

## Purpose
Maintain traceable prospect and candidate records, preserving source evidence, workspace boundaries, and lifecycle history.

## Workflow
1. Require workspace_id, campaign_id, and target_type on every record.
2. Keep customer and workforce records in separate logical pipelines even if they share storage infrastructure.
3. Normalize identifiers and deduplicate conservatively; do not merge people by name alone.
4. Preserve all source URLs, observation timestamps, evidence, and verification events.
5. Record lifecycle changes as timestamped events; do not silently overwrite status history.
6. Track consent/contact basis, suppression, opt-out, and retention/deletion requests separately from source visibility.
7. Restrict contact-level data to the relevant workspace and authorized users.
8. Support export with provenance and target_type intact.

## Output
Auditable records, lifecycle timeline, duplicate review queue, suppression state, and export manifest.

## Guardrails
- Never merge across workspaces without explicit approval.
- Never treat a public listing as permission to contact.
- Never erase opt-out history to make a record eligible again.
- Collect only fields necessary for the stated acquisition purpose.
- Keep candidate professional data distinct from customer commercial data.

## Acceptance checks
- [ ] Every record has workspace, campaign, and target type.
- [ ] Provenance and stage history survive updates.
- [ ] Cross-workspace access is prevented.
- [ ] Suppression and retention rules are enforced.
