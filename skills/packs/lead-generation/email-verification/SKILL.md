---
name: email-verification
description: Validate business email syntax and deliverability status through an approved provider.
version: 0.1.0
mode: portable
---

# Email Verification

## Purpose
Assess whether a supplied business email is syntactically valid and what a provider can responsibly infer about deliverability.

## Inputs
- Business email candidate and source.
- Approved verifier/provider and API credentials stored securely.
- Campaign retention and privacy rules.

## Workflow
1. Check syntax and domain format locally.
2. Use an approved verification provider only after configuration and cost/terms review.
3. Store the provider result, check timestamp, and uncertainty; distinguish valid, invalid, risky, unknown.
4. Do not send a test message to verify an address.
5. Apply suppression and opt-out checks separately from technical validity.

## Output
Email status plus provider, timestamp, and reason. Technical validity is not marketing permission.

## Guardrails
- Never claim deliverability is guaranteed.
- Do not expose API keys or send test emails to prospects.
- Do not treat a valid address as consent.

## Acceptance checks
- [ ] Unknown remains unknown when provider evidence is absent.
- [ ] Provider result is timestamped.
- [ ] Suppression status is checked independently.
