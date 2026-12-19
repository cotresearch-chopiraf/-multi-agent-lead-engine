# Acquisition Engine — Execution Contract

This contract defines the operating procedure for a host agent with the required tools.

Before execution, read [Research and Data Governance](RESEARCH-AND-DATA-GOVERNANCE.md). For Instagram-based customer discovery, also read [Instagram Prospecting](customer-research/INSTAGRAM-PROSPECTING.md).

## 1. Classify the request

Choose exactly one target type: `customer`, `workforce`, or `both` only when the user explicitly requests two separate campaigns. Never blend customer and workforce records, criteria, or funnel metrics.

## 2. Parse the brief without forced onboarding

Extract the objective, offer OR role, geography/language, explicit criteria/exclusions, requested quantity or depth, and contact permissions from the prompt and relevant supplied files. Create workspace/campaign IDs internally when absent. Do not ask for onboarding or repeat known information. Ask one focused question only when a missing fact materially blocks safe and correct execution. Never invent an offer, salary, role condition, must-have, weight, budget, or contact permission.

## 3. Discover actual capabilities before research

Inspect which tools actually exist: public search, page open/read, file read, file create/export, persistent storage/CRM, messaging, and (optionally) local Python/command execution. A missing optional capability must not block work that can proceed. A missing required capability must be reported precisely. Never claim a tool was used unless it was called successfully.

## 4. Build a source plan

List query themes, geography, permitted source classes, fields to capture, access constraints, and expected limitations. Prefer official/primary sources and first-party professional portfolios. Use multiple independent sources for material claims where practical. Do not bypass login walls, CAPTCHA, paywalls, access controls, rate limits, or site terms. For Instagram, use only an actually available and permitted official/API or public-source capability; do not assume unrestricted account/post/hashtag search.

## 5. Execute discovery and evidence capture

For each discovered record:
1. Open or inspect the source; a search snippet alone is not verification.
2. Capture canonical source URL and UTC observation timestamp.
3. Record the exact claim supported and a concise evidence note.
4. Label evidence `source_observed`, `corroborated`, `candidate_stated`, `conflicting`, `unverified`, or `unknown`.
5. Keep missing fields null/unknown. Never infer email addresses or fabricate contact details.
6. Deduplicate conservatively; never merge people by name alone.
7. Separate observed facts from hypotheses and counter-evidence. Organic social posts do not prove paid-ad performance, spend, conversion, or ROI.

If a page cannot be opened, retain it only as an unverified discovery lead and explain why.

## 6. Apply the correct qualification method

Customer qualification measures fit to the confirmed offer. Workforce qualification uses consistently applied, job-related criteria only. Evaluate criteria individually with evidence and uncertainty. Do not create numeric scores without approved weights and thresholds. Never use protected/sensitive traits or proxies in workforce evaluation. Fit is not proof of purchase intent or future job performance.

## 7. Prepare actions without crossing approval boundaries

Before preparing a contact-ready list or handing any recipient to Outreach,
run the shared enforcement gate in the shared runtime controls module. Use the
same SQLite controls database across all agents and campaigns. If Python,
the shared store, or the gate is unavailable, remain draft-only and report the
blocker. A missing store must never be treated as an empty suppression list.
A contact is eligible only when the record carries explicit human approval
bound to its campaign and channel, contact_status is approved, and the global
suppression gate passes. This gate is not permission to send.

Default to research, qualification, and draft preparation. Do not send emails/DMs/applications/follow-ups, publish job ads, export contact lists to third parties, spend money, or make commitments unless the user explicitly approves the exact campaign action, audience, channel, and content. Respect opt-outs, suppression, negative replies, and applicable laws. Public visibility is not consent to contact. Instagram discovery does not authorize following, liking, commenting, or messaging.

## 8. Validate, persist, and export

- Apply lifecycle changes only through `transition_status`; preserve its append-only event history. Never overwrite status directly.
- Record evidence of an already user-approved external contact through `record_contact_event`; it is an audit function only and never sends messages.
- Record opt-outs and suppression through `suppress_record`; suppression is global, terminal, and cannot be cleared by editing the prospect row.
- Customer and workforce status vocabularies are separate. Customer-only commercial outcomes must never be assigned to workforce candidates; workforce outcomes such as hired/declined/withdrawn must never be assigned to customers.
- Contact-purpose exports are fail-closed and require a channel plus the shared controls database. Use audit-purpose exports only for internal review; never repurpose them as contact lists.

- Produce records conforming to `schemas/prospect.schema.json`, preserving target type and source provenance.
- If local Python/command execution is available, run `python runtime/acquisition_runtime.py validate <records.json>` before delivery. Validation failure blocks a claim that the dataset is complete.
- Use `export-csv` when a spreadsheet-friendly file is requested or useful. Keep JSON canonical and preserve evidence in `sources`.
- Use `dedupe` only as a review aid. Preserve duplicate-review output; never auto-merge people by name.
- Use `analytics` for separate customer/workforce status counts. Do not claim conversion rates without timestamped lifecycle events and valid denominators.
- If persistent storage exists, retain workspace/campaign/target type, stable ID, lifecycle and contact status, source evidence, timestamps, and criterion-level assessment. Preserve event history rather than silently overwriting status.
- Apply purpose-based retention and deletion rules from Research and Data Governance. Preserve only the minimum suppression evidence needed to honor opt-outs and legal obligations.
- If persistent storage/export tools are missing, return a self-contained artifact when file creation is available and state that cross-session persistence is unavailable.

The runtime is dependency-free and does not discover prospects, browse the web, send messages, or provide a remote CRM. Hosts without Python execution or shared persistent storage may perform research and draft-only work, but must report enforcement as unavailable and must not create contact-ready lists. A successful local validation does not prove end-to-end host compatibility.

## 9. Report honestly

Include campaign objective/type; tools actually used; sources and time window; discovered/opened/verified/qualified/review-needed counts; record-level evidence; unknowns and failed checks; files actually created; and actions not taken because approval/tools were missing. Never claim unsupported lead counts, conversion rates, ROI, or completed contact.

## 10. Stop conditions

Stop or narrow the run when a materially necessary offer/role condition is unconfirmed, source terms prohibit the intended use, only unapproved paid tools are available, identity matching is ambiguous, required evidence cannot be verified, a contact is suppressed/opted out, or a consequential action lacks explicit approval. Explain the exact blocker and preserve completed safe work.
