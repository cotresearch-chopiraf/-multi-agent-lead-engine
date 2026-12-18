# Safety, Privacy, and Responsible Outreach

This project supports legitimate B2B research and sales workflows. It is not a bulk-spam tool.

## Non-negotiable controls
- Default to research-only and draft-only.
- Require explicit, campaign-specific approval before sending.
- Maintain a global and per-workspace suppression list; apply opt-outs immediately.
- Identify the sender honestly and use accurate subject lines and claims.
- Do not infer consent from a publicly visible email address.
- Do not collect sensitive personal data or profile individuals.
- Minimize collection; prefer role-based business contact channels where appropriate.
- Record source, collection time, purpose, and retention date for each contact.
- Provide deletion/export workflows and honor applicable rights.
- Respect source terms, robots directives, access controls, API limits, and local law.
- Do not evade spam filters, rotate identities to evade limits, or use deceptive tracking.

## Morocco and other jurisdictions
Before outreach, assess the laws that apply to the sender, recipient, data source, and communication channel. Public availability of an address does not automatically establish permission to send marketing. Obtain qualified local legal/compliance review where needed.

## Secret handling
Never commit API keys, OAuth tokens, app passwords, SMTP passwords, customer exports, or real prospect datasets. Use environment variables or a secrets manager. Commit only redacted examples.

## Approval record
Before sending, retain: workspace, campaign, channel/provider, audience query, recipient count, message version, schedule, sender identity, suppression check result, compliance basis, estimated cost, and approver.
