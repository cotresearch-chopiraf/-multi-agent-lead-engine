# Multi-Agent Customer & Workforce Acquisition Engine

A reusable, vendor-neutral automation framework for finding, researching, qualifying, and managing two kinds of prospects across separate business workspaces:

1. **Customers and business prospects** — companies, buyers, distributors, partners, and other customer-side targets.
2. **Workers and talent** — employees, contractors, specialists, and other workforce candidates.

This is one project and one reusable acquisition method, not a universal assistant for unrelated tasks. The user supplies the current project's target, requirements, and constraints; the engine does not assume prior project details or require a personal user profile.

## Shared acquisition lifecycle

`brief -> source plan -> discovery -> evidence enrichment -> verification -> qualification -> human review -> outreach draft -> approved contact -> reply handling -> CRM -> analytics`

Customer and workforce workflows share discovery, evidence, verification, qualification, outreach controls, CRM, and reporting. They use separate criteria and data handling where the target type differs.

## Repository structure

- `skills/packs/acquisition-engine/`: shared acquisition workflow plus workforce/talent sourcing.
- `skills/packs/lead-generation/`: existing customer/business prospecting skills retained for compatibility.
- `skills/core/`: minimal agent working method and supporting general capabilities.
- `schemas/`: structured record contracts.
- `runtime/`: dependency-free validation, deduplication, CSV export, and separate funnel summaries for records produced by the host agent.
- `config/`: safe example configuration.
- `integrations/`: optional provider notes and status.
- `adapters/`: host-specific usage guidance.
- `docs/`: architecture, data model, safety, and roadmap.
- `templates/`: blank reusable campaign and workspace templates.

## Start here

1. Read [AGENTS.md](AGENTS.md).
2. Read [Acquisition Engine skill pack](skills/packs/acquisition-engine/README.md).
3. Select the customer or workforce path for the current campaign.
4. Load only the skills needed for that acquisition run.
5. Keep each business workspace and campaign isolated.

## Cost and provider policy

The current MVP does not require Apify or any paid scraping API. [Apify remains frozen and disabled](integrations/apify/README.md). Use only search/browser capabilities already available in the host agent, permitted public sources, official websites, or user-provided files. Do not activate paid services or substitute paid scraping providers without explicit approval.

## Local runtime

The optional Python runtime validates evidence-backed JSON records, exports spreadsheet-friendly CSV, prepares duplicate-review files, and reports customer/workforce status counts separately. It does not perform web discovery, contact people, or provide persistent CRM. See [runtime instructions](runtime/README.md).

## Human control

Research, enrichment, scoring, drafts, and recommendations may be prepared within the available permissions. Sending messages, publishing, purchases, paid services, or consequential account actions require explicit approval. Contact status and opt-outs must be respected.

## Portability

Skills are portable instruction files, not automatically installed executable integrations. Each host agent must use its supported import and tool mechanisms. Never claim a skill or integration is installed unless the host confirms it.
