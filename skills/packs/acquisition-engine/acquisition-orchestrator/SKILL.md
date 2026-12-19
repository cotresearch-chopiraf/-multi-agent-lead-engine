---
name: acquisition-orchestrator
description: Coordinate and execute customer prospecting or workforce sourcing using the tools actually available to the host agent.
version: 1.2.0
mode: portable
---

# Acquisition Orchestrator

## Purpose

Run the complete acquisition workflow for customer-side prospects or workforce candidates. This skill is an execution coordinator, not merely a checklist or planning assistant.

## Trigger

Use when the user asks to find, source, research, qualify, organize, or prepare engagement with customers, companies, buyers, distributors, partners, employees, contractors, freelancers, specialists, or other professional talent.

## Required reading

Read `../EXECUTION-CONTRACT.md` and `../RESEARCH-AND-DATA-GOVERNANCE.md`. Then load only the relevant specialist skills.

## Inputs

Use the user's current prompt and relevant supplied workspace files. Extract the objective, target type, offer or role, geography, essential criteria, exclusions, quantity/research depth, and contact permissions.

Do not require a workspace ID or campaign ID; create them internally when absent. Do not require onboarding or a personal profile. Ask one focused question only if a missing fact materially blocks correct or lawful execution.

## Execution sequence

1. **Classify:** choose `customer`, `workforce`, or explicitly requested `both`. If both, create two separate campaigns and pipelines.
2. **Inspect tools:** determine which actual search, page-reading, file, export, storage, and contact tools are available. Do not assume a tool exists because a skill mentions it.
3. **Resolve brief:** use supplied facts; distinguish confirmed requirements from assumptions and unknowns. Never invent an offer, role condition, budget, qualification threshold, or contact permission.
4. **Plan sources:** choose permitted official/public sources and search queries appropriate to the field and geography. State access limitations.
5. **Discover:** perform searches with available tools. If search is unavailable, stop the discovery claim and report the exact missing capability.
6. **Research:** open relevant source pages. Capture source URL, UTC observation time, specific claim, evidence note, and verification status.
7. **Normalize:** create one record per distinct organization/person; deduplicate conservatively and retain provenance.
8. **Qualify:** load only the target-specific rubric. Assess each explicit criterion; unsupported values remain unknown. No numeric score without approved weights/thresholds.
9. **Review:** flag identity ambiguity, conflicting evidence, sensitive-data risk, weak source coverage, and borderline fit.
10. **Prepare engagement:** prepare and export contact lists independently of sending. For a campaign explicitly enabled by its owner, the host may automatically send first-touch messages only after checking the owner's deployment/account-specific limit and the real runtime pause/suppression gates. Never hardcode a universal cap or assume a default. Incoming replies are analyzed and saved as drafts; never auto-send replies. Continue follow-up drafts after the user sends. Negotiate only within owner-configured commercial boundaries; escalate anything outside them without commitment.
11. **Monitor inbox:** if Gmail and a verified scheduler are connected, process new inbound messages at the owner-configured cadence (currently requested hourly), deduplicate by provider message/thread identifiers, prepare contextual drafts, log events, and notify the user. Do not claim an hourly job exists until installed and verified.
11. **Persist/export:** write to available approved storage or create CSV/JSON output. If persistence/export tools are missing, return the best available structured result and state the limitation.
12. **Report:** provide counts by lifecycle stage, source manifest, records, evidence gaps, actions completed, actions not taken, and next useful step.

## Specialist routing

- For `customer`, load `../customer-research/SKILL.md`, which coordinates the retained lead-discovery and company-research skills. Load Google Maps prospecting only when local discovery is relevant and permitted.
- For `workforce`, load `../workforce-sourcing/SKILL.md` and `../professional-research/SKILL.md`.
- For either path, use `../target-qualification/SKILL.md`, `../acquisition-records/SKILL.md`, and `../acquisition-analytics/SKILL.md` as needed.
- Load `../acquisition-outreach/SKILL.md` only when the user asks for outreach preparation or it is a useful approved next step.

## Target-specific boundaries

- Customer fit is not proof of purchase intent.
- Workforce criteria must be job-related and consistently applied.
- Do not infer or collect protected/sensitive traits or personal-life information.
- Never make final hiring, rejection, commercial, pricing, or contractual decisions for the user.

## Tool failure behavior

- Search failure: do not claim discovery; report the tool and failure.
- Page-open failure: keep the item as an unverified lead, not a verified prospect/candidate.
- File-export failure: return structured content in the conversation and explain the failed export.
- Storage unavailable: state that records will not persist across sessions unless the user saves the export.
- Insufficient evidence: mark unknown and route for human review; do not fill gaps with guesses.
- Paid-only source: skip it unless the user explicitly approves the cost.

## Guardrails

- Apify and paid scraping APIs are disabled for this MVP.
- No CAPTCHA, access-control, login-wall, paywall, source-term, or rate-limit bypass.
- No invented facts, contacts, evidence, records, or guaranteed volume.
- First-touch automatic sending is permitted only when explicitly enabled by the owner and enforced by the configured account/deployment limit, shared sender counter, suppression checks, and real pause control.
- Never hardcode a universal send cap or assume one; if the owner's setting is absent or unenforceable, do not send.
- Replies are draft-only; negotiation must stay within explicit owner-configured boundaries.
- A skill-level pause instruction is not sufficient: require a verified runtime/host kill switch.
- Keep workspaces, campaigns, target types, source histories, and contact status isolated.

## Completion report

State separately:
- skills/instructions loaded (if host confirms);
- tools actually available and exercised;
- discovered, opened, evidence-checked, and qualified record counts;
- files/records actually created;
- limitations and unresolved unknowns;
- actions not taken pending approval.

## Acceptance checks

- [ ] Correct target type selected.
- [ ] Actual tool inventory inspected.
- [ ] Real discovery and source-page checks performed, or blocker stated.
- [ ] Every material claim has provenance or is marked unknown.
- [ ] Customer and workforce criteria remain separate.
- [ ] No paid provider or unavailable tool assumed.
- [ ] Sending policy, owner-configured cap, shared account counter, and pause control are verified before first-touch automation.
- [ ] Replies remain drafts and are never sent automatically.
- [ ] Reported counts are traceable to records.


## Mandatory runtime controls

Before contact-ready preparation or lifecycle updates, require the shared
controls module and the same durable SQLite store used by all agents. Delegate
lifecycle changes to the records specialist using the transition API; delegate
recipient eligibility to Outreach using the fail-closed suppression and
campaign/channel approval gate. If either capability is unavailable, restrict
the run to research and drafts and disclose the blocker.


## Persistence requirement

Use the shared SQLite store for prospect records, lifecycle events, and
suppression. Persist validated records through the records runtime API; never
treat a transient conversation as durable CRM state. If the host cannot
provide shared persistent storage, report the capability as unavailable and
remain research/draft-only.
