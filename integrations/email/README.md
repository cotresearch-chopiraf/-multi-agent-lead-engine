# Email Provider Integration Contract

Email sending is disabled by default. A provider adapter must implement draft/test/send/status/reply capabilities explicitly and document authentication, limits, costs, and retention.

## Required controls
- Authenticated sender identity and domain configuration.
- Suppression/opt-out check immediately before send.
- Human approval scoped to campaign, recipients, content, channel, and schedule.
- Test mode that sends only to user-controlled addresses.
- Rate and daily volume caps based on provider rules and compliance review.
- Idempotency key to prevent duplicate sends.
- Delivery events distinguished from actual inbox placement.

Do not use multiple accounts or sender identities to evade provider limits. Never store app passwords or tokens in this repository.
