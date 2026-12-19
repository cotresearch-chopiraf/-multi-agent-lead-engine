---
name: acquisition-records
description: Maintain separate, deduplicated, auditable customer and workforce prospect pipelines.
version: 1.1.0
mode: portable
---

# Acquisition Records

## Required reading

- [Execution Contract](../EXECUTION-CONTRACT.md)
- [Research and Data Governance](../RESEARCH-AND-DATA-GOVERNANCE.md)

## Purpose
Maintain traceable prospect and candidate records, preserving source evidence, workspace boundaries, and lifecycle history.

## Workflow
1. Require workspace_id, campaign_id, and target_type on every record.
2. Keep customer and workforce records in separate logical pipelines even if they share storage infrastructure.
3. Normalize identifiers and deduplicate conservatively; do not merge people by name alone.
4. Preserve source URLs, observation timestamps, evidence, and verification events.
5. Record lifecycle and outreach events as timestamped, evidence-backed events; distinguish draft creation from provider-confirmed sending, inbound receipt, reply-draft creation, user-sent replies, follow-ups, negotiation, offers, acceptance/rejection, and deal closure. Never invent a send event.
6. Track consent/contact basis, suppression, opt-out, sending-account configuration reference, pause state, and retention/deletion requests separately from source visibility. Do not store secrets or Gmail credentials in prospect records.
7. Restrict contact-level data to the relevant workspace and authorized users.
8. Validate against `../../../../schemas/prospect.schema.json`. Run the bundled validator at `references/runtime/acquisition_runtime.py` in native packages or `runtime/acquisition_runtime.py` in the universal package/repository checkout.
9. Contact-purpose export is fail-closed: supply `--channel` and the shared `--controls-db` path. Use `--purpose audit` only for internal audit exports; never repurpose audit output as a contact list.
10. Use `python runtime/acquisition_runtime.py dedupe <records.json> <unique.json> --duplicates <review.json>` as a review aid only.
11. If runtime/file tools are unavailable, return structured records in the host's supported format and disclose the limitation.

## Runtime availability

The validator and controls runtime are bundled inside generated native skill packages under `references/runtime/`. They are also available under `runtime/` in a repository checkout and the universal package. If Python execution or the shared SQLite store is unavailable, restrict the workflow to research and drafts; do not create contact-ready lists or claim enforcement.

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
- [ ] Provenance, lifecycle, and outreach event history survive updates.
- [ ] Draft and provider-confirmed send events are distinguishable and evidence-backed.
- [ ] Validation passes before export is described as complete.
- [ ] Duplicate review preserves ambiguous cases.
- [ ] Cross-workspace access is prevented.
- [ ] Suppression and retention rules are enforced.


## Lifecycle and suppression enforcement

Never change `status` directly. Use the shared
`references/runtime/acquisition_controls.py` transition API and preserve its append-only
event history. Use `suppress_record` for opt-outs/refusals; the durable global
suppression store is authoritative across campaigns and channels. Do not
delete suppression history or re-enable a record by editing its fields.


## Persistent local CRM records

Use the shared SQLite store through `save_record`, `get_record`, and
`list_records`. Store customer and workforce records in separate target_type
partitions. Direct changes to status or contact_status are rejected; route
them through lifecycle/suppression/contact-event APIs. The store is local
workspace persistence, not a hosted multi-tenant CRM. Keep the database out of
Git and secure the host filesystem.
