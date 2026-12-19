# Acquisition Runtime (local, dependency-free)

The core CLI is a deterministic layer for records produced by the host agent. It does not perform web search, scrape sites, or act as a remote CRM. The separate Gmail orchestration helper can invoke a host-supplied authenticated sender only after runtime gates pass; it does not hold credentials or connect to Gmail on its own.

## Requirements

- Python 3.10+
- Standard library only; no package installation or API key required.

## Commands

Run from the repository root:

```bash
python runtime/acquisition_runtime.py validate path/to/records.json
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/prospects.csv --purpose prospect
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/contacts.csv --channel email --controls-db data/acquisition-controls.sqlite3
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/audit.csv --purpose audit
python runtime/acquisition_runtime.py dedupe path/to/records.json exports/unique.json --duplicates exports/duplicates-review.json
python runtime/acquisition_runtime.py analytics path/to/records.json --output exports/funnel-report.json
python -m unittest discover -s tests/runtime -v
```

- `validate` exits 0 on success and 2 when records fail validation.
- `export-csv --purpose prospect` exports an internal prospect list and never triggers sending. `--purpose contact` is fail-closed and requires a trusted host-side owner verifier as well as suppression checks. `--purpose audit` explicitly exports all validated records for internal review.
- CSV output is UTF-8-with-BOM; nested evidence is retained as JSON text in the `sources` column.
- `dedupe` uses strong identifiers only: organization website domain, a person's public professional URL, or business email. Name-only person matches are never merged. Duplicate candidates are emitted for review.
- `analytics` reports separate customer and workforce counts. It does not calculate conversion rates from missing event history or claim ROI.

## Safety and limitations

- Never put secrets or unnecessary sensitive personal data in record files.
- A `verified` record is not consent to contact.
- The CLI does not send, publish, spend, or connect to external services.
- A local event-history store is provided; a full persistent CRM, automated discovery, and host-specific compatibility remain separate capabilities and must be tested in the host environment.


## Owner-configured outreach controls

`outreach_policy.py` adds the shared account-level enforcement layer for
first-touch email automation, pauses, inbox idempotency, and evidence-backed
events. `gmail_outreach.py` provides host-neutral orchestration functions for
Sent-folder reconciliation, first-touch sending, and reply-draft preparation. It defines **no message limit and no measurement-window default**.
The owner must configure both for each sending account before automation can
reserve a send. Every agent/project using the same mailbox must use the same
SQLite database and account identifier.

The host must supply trusted callbacks for owner authorization and provider
evidence verification. Agent-authored approval fields or a self-declared
boolean are not trusted authorization. If the host cannot protect these
callbacks from agent control, do not enable automatic sending.

The send sequence is:
1. Owner configures the account limit and rolling measurement window with
   `configure_account_limit`, and explicitly enables a campaign with
   `set_campaign_enabled`.
2. Before each reservation, the host reconciles the mailbox's Sent folder for
   the full configured rolling window, including messages sent manually or by
   other agents. It imports each sent message's provider ID, timestamp, and
   complete recipient list with `record_external_sent`, then provides
   verifiable evidence that reconciliation was complete. A prior manual email
   to the same prospect blocks an automated duplicate.
3. `reserve_first_touch` checks owner authorization, campaign enablement,
   account/campaign/prospect pauses, recipient approval state, global
   suppression, deduplication, Sent-folder reconciliation, and the shared
   rolling-window counter in one serialized reservation.
4. The host sends only the first-touch email through its authenticated provider
   integration. It calls `confirm_sent` only after the provider confirms the
   sent message ID and the trusted verifier validates it. A timeout or
   ambiguous result keeps the reservation occupied until reconciled; release a
   slot with `fail_send` only after a definitive provider failure.
5. `set_pause` supports account-wide, campaign, and individual-prospect
   pauses. The host must map owner commands to these controls and enforce the
   state at the actual send boundary.

For inbound processing, verify the Gmail message before
`register_inbound`. Use the message/thread IDs as idempotency keys, read the
relevant thread, create a Gmail draft, then call `mark_inbound_drafted` only
after verifying that the draft exists. Duplicate inbound IDs do not create
duplicate work. Replies are never sent automatically.

`record_outreach_event` requires a trusted evidence verifier. Draft creation,
confirmed sends, inbound receipt, user-sent replies, negotiation, offers, and
deal outcomes remain separate event types. Never infer a sent event from a
draft or from a tool timeout.

This is a runtime enforcement library plus a host-neutral Gmail orchestration
interface, not a Gmail credential provider or scheduler. The repository still
needs a target-host adapter that securely exposes the callbacks, authenticated
Gmail operations, and pause commands, plus a real recurring scheduler. Until
those pieces are installed and tested in the target agent, no automatic send or
hourly inbox-monitoring job may be described as active.

## Enforced suppression and lifecycle controls

The shared controls module is mandatory for every
agent that prepares contact-ready output or changes lifecycle state. It uses
only the Python standard library and a single shared SQLite database per
workspace. All agents must use the same database path; a missing/unreadable
store blocks contact eligibility.

- Record opt-outs with `suppress_record(db, record, reason, opted_out=True)`.
  Suppression is durable and global across campaigns/channels. It cannot be
  cleared by editing a prospect row.
- Check every recipient/channel with `contact_block_reason(record, channel, db, owner_verifier=trusted_host_callback)`.
  A result other than `None` is a hard block. Agent-authored approval fields
  are not trusted.
- Apply status changes with `transition_status(db, record, new_status, actor, reason)`.
  It rejects illegal cross-pipeline transitions and appends an audit event.
- `save_record(db, record)`, `get_record(db, workspace_id, record_id)`, and
  `list_records(db, workspace_id, target_type, campaign_id)` provide local,
  persistent prospect storage. Direct lifecycle/contact status edits are rejected.
- `lifecycle_history(db, record_id)` reads the event history.
- `record_contact_event(...)` records evidence of a user-approved external contact; it never sends anything.
- Internal prospect-list export is separate from sending:
  `python runtime/acquisition_runtime.py export-csv records.json prospects.csv --purpose prospect`.
  This does not authorize or trigger any message.
- Contact-purpose export requires a trusted host verifier and remains blocked
  from the plain CLI when that verifier is unavailable.
- Audit export must be explicitly requested:
  `python runtime/acquisition_runtime.py export-csv records.json audit.csv --purpose audit`

Initialize the shared store once per workspace (and configure every agent to
use this exact same path):

```bash
python -c "from runtime.acquisition_controls import initialize_controls_store; initialize_controls_store('data/acquisition-controls.sqlite3')"
```

The legacy contact approval object is evidence metadata only; it is not proof
that the human approver is genuine. Contact checks and contact-purpose exports
require a trusted host-side owner verifier. The same store path must be
configured across every agent. Re-check suppression immediately before every
external action. The newer outreach policy module additionally requires
provider verification and an account-wide Sent-folder reconciliation before
each first-touch reservation. A host that cannot provide these trusted
interfaces must keep sending disabled. The host agent must persist the record
returned by a lifecycle operation. Direct status edits are prohibited.


## Append-only outreach audit limitations

The outreach policy database installs SQLite triggers that reject deletion of
outreach events, outbound attempts, and recipient rows, reject edits to outreach
events, constrain outbound-attempt status transitions, and append setting
changes to `outreach_settings_history`. These controls protect against
accidental or casual SQL edits through the application connection. They are
not a security boundary against a hostile actor who can replace the database
file, drop triggers, or otherwise has unrestricted write access to the SQLite
database.
