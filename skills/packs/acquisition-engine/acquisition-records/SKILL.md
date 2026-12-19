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
5. Record lifecycle changes as timestamped events; do not silently overwrite status history.
6. Track consent/contact basis, suppression, opt-out, and retention/deletion requests separately from source visibility.
7. Restrict contact-level data to the relevant workspace and authorized users.
8. Validate against `../../../../schemas/prospect.schema.json`. If local Python is available and the repository checkout is present, run `python runtime/acquisition_runtime.py validate <records.json>`.
9. Export with `python runtime/acquisition_runtime.py export-csv <records.json> <output.csv>`. Retain JSON as canonical data and keep provenance in `sources`.
10. Use `python runtime/acquisition_runtime.py dedupe <records.json> <unique.json> --duplicates <review.json>` as a review aid only.
11. If runtime/file tools are unavailable, return structured records in the host's supported format and disclose the limitation.

## Runtime availability

The runtime CLI is not bundled inside standalone native skill packages. Its commands work only from a repository checkout root where `runtime/acquisition_runtime.py` exists. If that checkout is unavailable, do not claim CLI validation, export, deduplication, or analytics; use host-supported structured output and disclose the limitation.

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
