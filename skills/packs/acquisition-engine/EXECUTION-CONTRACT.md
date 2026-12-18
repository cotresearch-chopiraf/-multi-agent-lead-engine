# Acquisition Engine — Execution Contract

This contract turns the skill pack from a list of recommended stages into an executable operating procedure for any host agent that has the required tools.

## 1. Classify the request

Choose exactly one target type:

- `customer`: organizations or business-side people relevant to a confirmed offer.
- `workforce`: people who may fit a confirmed professional role or capability need.
- `both`: only when the user explicitly requests two separate campaigns.

Do not blend customer and workforce records, criteria, or funnel metrics.

## 2. Parse the brief without forced onboarding

Extract from the user's prompt and relevant supplied files:

- target type and desired outcome;
- product/service offer OR role/capability;
- geography and language, if stated;
- essential fit criteria and exclusions;
- requested number / research depth, if stated;
- permitted contact channels and approval boundaries.

Create a workspace and campaign identifier internally when none is supplied. Use a stable readable slug plus a unique suffix; do not ask the user to invent IDs.

Do not ask for a profile or repeat information already provided. If a missing fact materially changes who should be found or whether the work is lawful/safe, ask one focused question. Otherwise proceed with a clearly labeled narrow assumption and keep the assumption editable.

Do not invent a commercial offer, salary, role conditions, must-have criteria, scoring weights, budget, or contact permission.

## 3. Discover actual capabilities before research

Inspect the tools available in the current host. Record which of these exist:

| Capability | Required for |
|---|---|
| Public web search | Finding candidate organizations / professionals |
| Page open / browser read | Checking evidence on source pages |
| File read | Using user-provided lists and briefs |
| File create / export | Delivering CSV, JSON, XLSX, or equivalent |
| Persistent storage / CRM | Maintaining records across runs |
| Email / messaging | Contact only after campaign-specific approval |

A missing optional capability must not block research that can still be performed. A missing required capability must be reported precisely. Never claim a tool was used unless it was called successfully.

## 4. Build a source plan

Before searching, write a compact source plan with:

- query themes and target geography;
- source classes (official sites, public directories, professional portfolios, permitted public profiles, user-provided files);
- fields to capture;
- source access constraints;
- expected limitations.

Prefer primary/official sources for company facts and first-party professional portfolios or public professional profiles for candidate claims. Use multiple independent sources for material claims where practical.

Do not bypass login walls, CAPTCHA, paywalls, access controls, rate limits, or site terms. No bulk scraping is implied by browser/search access.

## 5. Execute discovery and evidence capture

For every discovered record:

1. Open or inspect the source; a search snippet alone is not verification.
2. Capture the canonical source URL and UTC observation timestamp.
3. Record the specific claim supported by that source.
4. Preserve a short evidence excerpt or concise factual note.
5. Label evidence as `source_observed`, `corroborated`, `candidate_stated`, `conflicting`, `unverified`, or `unknown`.
6. Keep missing fields null/unknown. Never infer email addresses or fabricate contact details.
7. Deduplicate conservatively. Do not merge people by name alone.

If a page cannot be opened, retain it only as an unverified discovery lead and say why it could not be checked.

## 6. Apply the correct qualification method

Customer qualification must measure fit to the confirmed offer. Workforce qualification must use consistently applied, job-related criteria only.

Evaluate criteria individually with evidence and uncertainty. Do not create a numeric score unless the campaign contains explicit approved weights and thresholds. Never use protected or sensitive traits, or proxies for them, in workforce evaluation.

A high-fit record is not proof of purchase intent or proof that a candidate will perform successfully.

## 7. Prepare actions without crossing approval boundaries

The default output is research, qualification, and draft preparation.

Do not send emails, DMs, applications, follow-ups, publish job ads, export contact lists to third parties, spend money, or make commitments unless the user explicitly approves the exact campaign action, audience, channel, and relevant content.

Respect opt-outs, suppression status, negative replies, and applicable laws. A public business listing or professional profile is not consent to contact.

## 8. Persist and export

If persistent storage exists, create or update records with:

- `workspace_id`, `campaign_id`, `target_type`;
- stable record ID and entity kind;
- lifecycle status and contact status;
- source URL, observation timestamp, claim, evidence, and verification state;
- criterion-level qualification and unknowns;
- created/updated timestamps.

Preserve event history rather than silently overwriting status. If persistent storage is unavailable, return a self-contained CSV/JSON artifact and state that cross-session persistence is not available.

## 9. Report honestly

The final report must include:

- campaign objective and target type;
- tools actually used;
- sources searched and date/time window;
- discovered, opened/researched, verified, qualified, and review-needed counts;
- record-level evidence and source links;
- unknown fields and failed checks;
- files/records actually created;
- actions not taken because approval or tools were missing.

Do not claim a lead count, verification rate, conversion rate, ROI, or completed contact unless it is supported by the actual records and events.

## 10. Stop conditions

Stop or narrow the run when:

- the user has not confirmed a materially necessary offer or role condition;
- sources prohibit the intended access/use;
- the only available route requires paid tools not approved by the user;
- identity matching is ambiguous;
- required evidence cannot be verified;
- a contact is opted out or suppressed;
- a consequential action lacks explicit approval.

Explain the exact blocker and preserve completed safe work.
