# Operational Readiness

The following capabilities are REQUIRED FOR INTEGRATION, NOT IMPLEMENTED by this repository. Automatic sending and scheduled inbox monitoring must remain disabled until each item is installed and verified in the target host.

## Gmail authorization and least-privilege scopes

- Draft preparation only: request the narrow Gmail compose/draft scope needed to create, inspect, and update drafts. Do not request send permission for draft-only operation.
- First-touch sending: request Gmail send scope only when the owner explicitly enables an eligible campaign and a trusted host enforces account policy. Keep this permission out of research-only deployments.
- Sent reconciliation: use the narrowest read-only scope that can list and inspect Sent messages and recipient metadata for the complete configured rolling window. Avoid broad mailbox read access when a narrower Sent-only permission is supported.
- Keep OAuth tokens in a host-controlled secret store; never expose tokens to agent prompts, skill files, logs, or prospect records.

## Account identity binding

Bind the authenticated Gmail mailbox identity to the configured account_id at OAuth completion and re-verify that binding before every send and Sent reconciliation. Reject mismatches, mailbox changes, revoked authorization, and ambiguous identities. All agents and campaigns using the same mailbox must share the same account identifier and durable counter store.

## Trusted verifier boundary

Register owner authorization and provider-evidence verifiers once inside the trusted host at initialization. Agents must not supply or replace verifier callbacks per operation. The trusted boundary must independently verify campaign enablement, owner authority, provider message identity, recipient identity, Sent evidence, and pause state. A Python callback inside the same process is not a security boundary against arbitrary code in that process.

## Real recurring scheduler

Install a host-managed recurring job for the requested hourly inbox polling. It must use idempotent message/thread identifiers; persist a polling cursor and processing intent before side effects; recover safely after crashes and expired leases; retry transient errors without duplicate drafts; surface authentication, quota, partial-page, and scheduler failures; and provide observable last-success/next-run health. A skill instruction or agent timer is not a scheduler.

## Complete Sent reconciliation

The Gmail adapter must paginate through the entire Sent result set covering the configured rolling window, including every page/token. It must return explicit completeness evidence, mailbox identity, query window, page count, and a stable evidence reference. Partial results, missing recipient metadata, expired page tokens, and API errors must fail closed. Deduplicate by provider message ID and import every recipient address before reserving a new send.

## Deployment verification checklist

Before enabling sending, test OAuth scope boundaries, account binding, verifier isolation, pause enforcement at the final send boundary, crash recovery, complete pagination, shared counters under concurrent agents, and provider idempotency. Test separately in each target host; repository tests do not establish compatibility with Muse, Claude Code, Codex, or Manus.