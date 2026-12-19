# Architecture

## Principle
One shared acquisition engine supports two distinct target classes across isolated business workspaces:
- **Customer-side prospects:** companies, buyers, distributors, partners, and other organizations or business contacts.
- **Workforce-side candidates:** employees, contractors, specialists, and other professional talent.

This is a focused acquisition system, not a universal assistant. Skills define repeatable workflows; adapters expose host-agent capabilities; integrations provide optional data or action access.

## Layers
1. **Workspace** — the current business/project's confirmed acquisition objective, offer or role, target profile, geography, exclusions, language, and permitted channels.
2. **Campaign** — one dated objective with target type, source plan, qualification rubric, and review policy. Sending limits are configured by the deployment owner per sending account, not hardcoded in skills or campaign templates.
3. **Discovery and evidence** — candidate records, source URLs, observation timestamps, evidence excerpts, and verification status.
4. **Qualification** — customer-fit criteria for commercial prospects; job-related criteria for workforce candidates. Never reuse one scorecard for both.
5. **Engagement** — tailored drafts, follow-up queue, reply classification, and human approval gates.
6. **CRM and analytics** — separate customer and candidate pipelines, deduplication, audit history, and funnel reporting.
7. **Adapters and integrations** — agent-native search/browser, permitted public sources, user-provided files, and optional explicitly approved providers.

## Standard lifecycle
`brief -> source_plan -> discovered -> researched -> verified -> qualified -> human_review -> outreach_drafted -> approved -> contacted -> replied -> converted_or_closed`

Stage names may be specialized by target type. Preserve stage history; never overwrite evidence with assumptions.

## Workspace and target isolation
Each campaign belongs to exactly one workspace and has an explicit `target_type` of `customer` or `workforce`. Records must retain their target type. Customer and candidate pipelines may share technical infrastructure but must not share qualification rubrics, sensitive fields, or contact histories by default. Cross-workspace reporting may aggregate counts but must not expose contact-level data.

## Provider neutrality and MVP cost policy
No single search provider is mandatory. Prefer capabilities already available in the host agent, official websites, permitted public directories, and user-provided CSV/XLSX files. Apify is frozen/disabled for the current MVP. Do not activate paid scraping APIs or substitute providers without explicit approval. If no suitable discovery capability exists, report the limitation and offer import/manual research rather than pretending to have searched.

## Human approval gates
First-touch automation may run only for an explicitly owner-enabled campaign with a configured account-specific limit/window, shared counter, complete Sent-mailbox reconciliation, suppression checks, and a real pause control enforced at send time. Incoming replies remain drafts for the user to send. Contact-list export never triggers sending. Publishing job ads, paid data collection, and hiring/commercial commitments require their own explicit owner authorization.
