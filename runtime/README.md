# Acquisition Runtime (local, dependency-free)

The runtime is a deterministic layer for records produced by the host agent. It does **not** perform web search, scrape sites, send messages, or act as a remote CRM. The host agent remains responsible for discovery and evidence collection; this CLI validates and packages those results.

## Requirements

- Python 3.10+
- Standard library only; no package installation or API key required.

## Commands

Run from the repository root:

```bash
python runtime/acquisition_runtime.py validate path/to/records.json
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/contacts.csv --channel email --controls-db data/acquisition-controls.sqlite3
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/audit.csv --purpose audit
python runtime/acquisition_runtime.py dedupe path/to/records.json exports/unique.json --duplicates exports/duplicates-review.json
python runtime/acquisition_runtime.py analytics path/to/records.json --output exports/funnel-report.json
python -m unittest discover -s tests/runtime -v
```

- `validate` exits 0 on success and 2 when records fail validation.
- `export-csv` writes spreadsheet-friendly UTF-8-with-BOM CSV; nested evidence is retained as JSON text in the `sources` column.
- `dedupe` uses strong identifiers only: organization website domain, a person's public professional URL, or business email. Name-only person matches are never merged. Duplicate candidates are emitted for review.
- `analytics` reports separate customer and workforce counts. It does not calculate conversion rates from missing event history or claim ROI.

## Safety and limitations

- Never put secrets or unnecessary sensitive personal data in record files.
- A `verified` record is not consent to contact.
- The CLI does not send, publish, spend, or connect to external services.
- A local event-history store is provided; a full persistent CRM, automated discovery, and host-specific compatibility remain separate capabilities and must be tested in the host environment.


## Enforced suppression and lifecycle controls

The shared controls module is mandatory for every
agent that prepares contact-ready output or changes lifecycle state. It uses
only the Python standard library and a single shared SQLite database per
workspace. All agents must use the same database path; a missing/unreadable
store blocks contact eligibility.

- Record opt-outs with `suppress_record(db, record, reason, opted_out=True)`.
  Suppression is durable and global across campaigns/channels. It cannot be
  cleared by editing a prospect row.
- Check every recipient/channel with `contact_block_reason(record, channel, db)`.
  A result other than `None` is a hard block.
- Apply status changes with `transition_status(db, record, new_status, actor, reason)`.
  It rejects illegal cross-pipeline transitions and appends an audit event.
- New records must start at `discovered`. Imported `suppressed`/`opted_out`
  records are accepted only with a non-empty `suppression_reason`, and their
  identifiers are added to global suppression.
- `save_record(db, record)`, `get_record(db, workspace_id, record_id)`, and
  `list_records(db, workspace_id, target_type, campaign_id)` provide local,
  persistent prospect storage. The SQLite schema adds guard triggers against
  direct status changes, terminal-state inserts, and edits/deletes of lifecycle
  or suppression history.
- `lifecycle_history(db, record_id)` reads append-only event history.
- `record_contact_event(...)` is currently blocked: the runtime has no trusted
  host-side human-approval verifier. Agent-supplied approval fields or evidence
  strings cannot unlock contact. The function never sends anything.
- Contact CSV export is fail-closed by default:
  `python runtime/acquisition_runtime.py export-csv records.json contacts.csv --channel email --controls-db data/acquisition-controls.sqlite3`
- Audit export must be explicitly requested:
  `python runtime/acquisition_runtime.py export-csv records.json audit.csv --purpose audit`

Initialize the shared store once per workspace (and configure every agent to
use this exact same path):

```bash
python -c "from runtime.acquisition_controls import initialize_controls_store; initialize_controls_store('data/acquisition-controls.sqlite3')"
```

**Contact is disabled by default in this release.** The runtime does not yet
contain a trusted host-side approval verifier, so `contact_block_reason`
returns a hard block even when record fields claim approval. Contact CSV
exports and contact-event recording therefore remain unavailable until a
verifier is implemented and independently tested. This is intentional
fail-closed behavior, not an invitation to bypass the gate.

Configure exactly the same database path for all agents in a workspace. If
the host cannot share durable storage, it is research/drafting-only and must
not generate contact-ready lists. Re-check suppression immediately before any
future external action. Approval never overrides suppression and never
authorizes sending; each external action still requires separate user approval.

SQLite triggers prevent common accidental direct SQL edits, but they are not
tamper-proof against someone with write access to the database file who can
change its schema or replace the file. Lifecycle/suppression identity keys
currently use unsalted SHA-256, not HMAC; phone normalization strips
punctuation but does not perform country-aware E.164 normalization. These are
known limitations, not guarantees of cryptographic privacy or complete
identity matching. Do not rely on this local database as a security boundary
against a hostile machine owner.
