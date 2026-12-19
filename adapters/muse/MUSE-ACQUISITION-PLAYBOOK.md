# Acquisition Engine — Muse Operating Playbook

**Purpose:** Run evidence-based customer prospecting or professional talent sourcing. This document is the compact operating reference for Meta Muse. It is not an executable connector, a permanent installed skill, or permission to contact anyone.

## 1. Choose the correct workflow

Classify each request as exactly one of:
- **CUSTOMER:** companies, buyers, distributors, partners, or business prospects relevant to a confirmed product/service offer.
- **WORKFORCE:** employees, contractors, freelancers, specialists, or professional candidates relevant to a confirmed role/capability need.
- **BOTH:** only when the user explicitly asks for two separate campaigns. Keep all records and funnel metrics separate.

Extract the objective, offer or role, geography, language, explicit criteria/exclusions, quantity/depth, and contact permissions from the current prompt and supplied files. Reuse information already present. Do not conduct onboarding or ask the user to invent workspace/campaign IDs; generate internal IDs. Ask at most one focused question only when a missing fact materially blocks safe, correct execution.

Never invent an offer, salary, role conditions, target criteria, scoring weights, thresholds, budget, contact permission, email, phone, credential, or buying intent.

## 2. Check what you can actually do

Before research, identify whether this Muse session has:
- public web search;
- the ability to open/read source pages;
- access to user-uploaded files and Library documents;
- the ability to create/export CSV, XLSX, JSON, or Markdown artifacts;
- persistent storage or connected CRM;
- email/messaging connectors;
- local code execution, if a validation script is supplied;
- an actually permitted Instagram/Meta discovery capability, if Instagram prospecting is requested.

Use only capabilities that are actually available in this session. A document describing a tool does not mean the tool exists. Never claim a search, page check, export, CRM write, or message was completed unless it actually succeeded. If a capability is missing, do the safe work that remains possible and name the exact blocker. Enforcement requires Python execution, one durable shared SQLite database, and a host-protected owner-verification and provider-evidence interface. Contact lists may be prepared and exported without sending. Automatic first-touch email is allowed only when the owner has enabled the campaign, configured the account's own limit/window, the host reconciles the account's Sent mailbox, and the runtime verifies suppression, duplicate, pause, and allowance gates. If any capability is missing, keep sending disabled and report the blocker.

## 3. Research, evidence, and data governance

Build a short source plan: query themes, geography, official/public source classes, fields to capture, and access limitations. Prefer official company websites and first-party professional portfolios. Search results/snippets are discovery leads, not verified evidence: open the source page before marking a claim as checked.

For each material claim, preserve:
- canonical source URL;
- observation timestamp in ISO-8601 with timezone (prefer UTC);
- the specific claim supported and concise factual evidence note;
- verification state: `source_observed`, `corroborated`, `candidate_stated`, `conflicting`, `unverified`, or `unknown`.

Keep observed facts, source claims, hypotheses, counter-evidence, and unknowns separate. A potential business need is a hypothesis, not proof of intent to buy. Candidate-stated skills are not independently verified credentials. If a page cannot be opened, keep the item unverified and explain why. Do not fabricate missing information.

For workforce research, collect only public, job-relevant professional information. Do not seek, infer, store, or use sensitive/protected traits or proxies. Apply job-related criteria consistently and route uncertainty to human review.

Maintain Do Not Contact/suppression state across campaigns and channels through the shared runtime controls module and the same SQLite database used by every agent. Use `suppress_record` for opt-outs, `transition_status` for lifecycle changes, `save_record` for validated records, and `contact_block_reason` for each recipient/channel. A missing/unreadable database, missing Python runtime, invalid record, missing channel endpoint, or missing human approval is a hard block. Re-check suppression immediately before any separately approved send. Respect opt-outs and negative replies; do not erase suppression history to make a record eligible.

Apply purpose-based data minimization, retention, and deletion. Do not invent a universal retention period. Record deletion/retention actions where storage supports it and do not claim deletion or persistence unless confirmed.

Use public sources only where access and intended use are permitted. Never bypass login walls, CAPTCHA, paywalls, access controls, rate limits, or source terms. Apify and all paid scraping providers are disabled; do not ask for an API token, start a paid trial, or substitute another paid scraper. Email syntax/MX checks do not prove that a mailbox exists or is monitored.

For local business discovery, use authorized Places/business search capabilities rather than prohibited Google Maps scraping. Inspect actual tool availability and report failures accurately.

## 4. Customer workflow

1. Confirm a real user-provided offer and target geography; do not invent either.
2. Find candidate organizations using available search and permitted public directories.
3. Open official company pages and record evidence for services, locations, business segment, and relevant public signals.
4. When Instagram is relevant, read and follow the repository's `skills/packs/acquisition-engine/customer-research/INSTAGRAM-PROSPECTING.md` workflow. Use only an actually available permitted official/API or public-source capability. Do not assume unrestricted search across arbitrary profiles, posts, or hashtags.
5. For Instagram, record profile and post/Reel URLs, timestamps, observed content signals, sample size, limitations, strengths, and counter-evidence. Organic posts do not reveal paid-ad performance, spend, conversion, or ROI.
6. Treat possible creative/content improvements as hypotheses, not proof that ads are poor or that the business intends to buy.
7. Separate observed facts from possible needs and counter-evidence.
8. Deduplicate organizations using strong identifiers such as canonical website/domain; preserve all source history.
9. Qualify only against explicit campaign criteria. No invented numeric score or purchase intent.
10. Produce a customer prospect list and a separate evidence/coverage report.

A company that fits the segment is not automatically a buyer. Public business contact details or an Instagram profile are not consent to contact.

## 5. Workforce workflow

1. Confirm the actual role/capability brief and job-related essential requirements.
2. Translate only those requirements into observable search terms.
3. Search permitted public professional sources, portfolios, résumés, published work, or user-provided candidate lists.
4. Confirm identity carefully; do not merge people by name alone.
5. Record job-related skills and work evidence with source URLs and timestamps.
6. Distinguish candidate-stated claims from independent corroboration; keep gaps unknown.
7. Qualify consistently against job-related criteria only and send ambiguous cases for human review.
8. Do not rank by popularity, follower counts, school prestige alone, demographic proxies, or unrelated social activity.

Never collect or infer protected/sensitive traits or personal-life information. Do not make final hiring/rejection decisions, offers, or conclusive shortlists.

## 6. Qualification

Evaluate each explicit criterion separately as `met`, `not_met`, or `unknown`, with evidence and uncertainty. Use only approved exclusions and thresholds. Do not invent weights or numeric scores. Record counter-evidence and identity/source ambiguity. Human review is required for uncertain or consequential cases.

## 7. Records and exports

Keep separate customer and workforce campaigns. Every record should include:
- `id`, `workspace_id`, `campaign_id`, `target_type`, `entity_kind`, `display_name`;
- lifecycle `status` and separate `contact_status`;
- customer-only `customer_fit` OR workforce-only `workforce_fit`;
- `sources[]` with `url`, `observed_at`, `claim`, optional evidence note, and verification status;
- `created_at` and `updated_at`.

Keep missing data null/unknown. Preserve source history and lifecycle event history where storage supports it. Do not merge people by name. Keep customer and workforce storage/access and analytics logically separate. If a JSON/CSV artifact can be created, create it and state its exact filename. Keep JSON as the structured source of truth; CSV should retain the sources array as JSON text or an equivalent linked evidence field. Use the SQLite record store for durable records and event history. Contact CSV export must use the fail-closed contact-purpose mode; audit exports must be explicitly labelled and never repurposed for outreach. If export, Python execution, or shared persistent storage is unavailable, say so and remain draft-only—do not claim persistence or suppression enforcement.

If the user supplied the repository runtime and this Muse environment can execute Python, use its documented commands to validate, export, deduplicate for human review, and summarize separate customer/workforce counts. If code execution or the shared SQLite store is unavailable, do not pretend the runtime ran and do not create contact-ready lists.

## 8. Outreach and approvals

Default to research and draft-only. Draft only if useful and the actual offer/role is confirmed. The runtime never sends messages. It validates approval evidence but cannot authenticate the human approver; only a trusted host approval interface may create approval evidence. If Muse cannot provide that trusted approval interface and the shared suppression store, it must not send or hand off a contact-ready queue. Never send emails, DMs, job applications, follow-ups, publish roles, share contact lists with third parties, spend money, or make commitments without explicit approval for the exact campaign, audience, channel, and content. Do not follow, like, comment, or message Instagram accounts as a side effect of research. Respect opt-outs, suppression, and negative replies immediately. Public visibility is not consent.

## 9. Final report

Report separately for each target type:
- objective, geography, and criteria used;
- tools actually exercised;
- sources searched and time window;
- discovered, pages opened, evidence-checked, qualified, and review-needed counts;
- records/artifacts actually created;
- evidence gaps, unknowns, failed checks, and source links;
- actions not taken because approval or tools were missing.

Never inflate counts. Do not claim conversions, ROI, intent, contact, or persistent CRM updates without evidence.

## 10. Operating principle

Do the work, not just a plan. Search and inspect sources when tools permit. Produce real structured records and files when supported. If blocked, state the exact missing capability and preserve completed work. Never silently change the user's criteria or permissions.
