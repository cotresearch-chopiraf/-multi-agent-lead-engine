# Universal Agent Integration Contract

This package is the vendor-neutral source for hosts that do not have a native
adapter. It is designed to be loaded as project instructions plus executable
Python controls; it is not a claim that every agent product supports automatic
skill discovery.

## Required startup handshake

1. Read the canonical orchestrator, Execution Contract, Research and Data
   Governance, all eight specialist skills, the prospect schema, and the runtime
   README.
2. Identify the host's documented skill-loading mechanism and actual tools.
   Never claim native installation unless the host confirms discovery.
3. Keep customer and workforce campaigns, criteria, records, and analytics
   separate.
4. Persist validated records through `save_record(db, record)` in the shared
   SQLite store; do not rely on chat history as the CRM.
5. Before any contact-related preparation, identify the one shared SQLite
   controls database path for the workspace. If it is missing, unreadable, or
   differs between agents, fail closed and do not create contact-ready output.
6. Run lifecycle changes through `runtime/acquisition_controls.py` and persist
   the returned record. Never edit lifecycle status directly.
7. Run every contact candidate through `contact_block_reason(record, channel,
   db_path)`. Only a `None` result is eligible for a human-reviewed next step.
   After a separately user-approved external action, record evidence with
   `record_contact_event(...)`; it never sends. This is not permission to send;
   the separate user approval contract still applies.
8. Record opt-outs with `suppress_record(...)`. Suppression is global across
   campaigns and channels, durable, terminal, and cannot be cleared by editing
   a prospect record.
9. Export contact lists only through the runtime's contact-purpose export.
   Audit exports must be explicitly marked as audit and must never be repurposed
   as contact lists.
10. If Python execution or persistent shared storage is unavailable, perform
   safe research and draft-only work, report the exact limitation, and do not
   claim suppression or lifecycle enforcement was executed.

## Portability model

- Canonical source: `skills/packs/acquisition-engine/`.
- Python controls: `runtime/acquisition_controls.py` (standard library only).
- Schema: `schemas/prospect.schema.json`.
- Native packages are generated for Codex and Claude Code.
- Manus receives a self-contained skill archive.
- Meta Muse consumer app receives a playbook handoff, not an assumed native
  installer.
- Other agents receive this universal package and must follow their own
  documented import mechanism.

An agent that cannot load files, execute Python, or share the SQLite database
cannot provide the full enforced workflow. It may still provide bounded,
read-only research, but it must be labelled partial and must never bypass the
controls.


## Human approval trust boundary

The runtime checks the structure and campaign/channel scope of approval
evidence; it does not authenticate the human identity. A host must only create
approval records from a trusted human-controlled interface. Re-check the
suppression gate immediately before every external action. If the host cannot
provide authenticated approvals, it must not claim contact approval is enforced.
