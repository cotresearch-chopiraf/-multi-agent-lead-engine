# Multi-Agent Customer & Workforce Acquisition Engine

A reusable, vendor-neutral automation framework for finding, researching, qualifying, and managing two kinds of prospects across separate business workspaces:

1. **Customers and business prospects** — companies, buyers, distributors, partners, and other customer-side targets.
2. **Workers and talent** — employees, contractors, specialists, and other workforce candidates.

This is one project and one reusable acquisition method, not a universal assistant for unrelated tasks. The user supplies the current project's target, requirements, and constraints; the engine does not assume prior project details or require a personal user profile.

## Shared acquisition lifecycle

`brief -> source plan -> discovery -> evidence enrichment -> verification -> qualification -> human review -> outreach draft -> approved contact -> reply handling -> CRM -> analytics`

Customer and workforce workflows share discovery, evidence, verification, qualification, outreach controls, CRM, and reporting. They use separate criteria and data handling where the target type differs.

## Repository structure

- `skills/packs/acquisition-engine/`: canonical shared acquisition workflow plus workforce/talent sourcing.
- `.agents/skills/`: generated native Codex project skills.
- `.claude/skills/`: generated native Claude Code project skills.
- `skills/packs/lead-generation/`: existing customer/business prospecting skills retained for compatibility.
- `skills/core/`: minimal agent working method and supporting general capabilities.
- `schemas/`: structured record contracts.
- `runtime/`: dependency-free validation, deduplication, CSV export, and separate funnel summaries for records produced by the host agent.
- `scripts/build_skill_packages.py`: regenerates native skill folders and builds the Manus `.skill` archive.
- `integrations/`: optional provider notes and status.
- `adapters/`: host-specific usage and import guidance.
- `docs/`: architecture, data model, safety, and platform compatibility.
- `templates/`: blank reusable campaign and workspace templates.

## Quick operating guide

Read the [English quick operating guide](adapters/universal/START-HERE.md) to choose the right package and understand the current operating boundaries.

## Start here

1. Read [AGENTS.md](AGENTS.md).
2. Read the [Acquisition Engine skill pack](skills/packs/acquisition-engine/README.md).
3. Select the customer or workforce path for the current campaign.
4. Load only the skills needed for that acquisition run.
5. Keep each business workspace and campaign isolated.

## Platform packages

Canonical acquisition instructions are maintained once under `skills/packs/acquisition-engine/`. Native Codex and Claude Code folders are generated from those sources; the Manus package is built as `dist/acquisition-engine.skill`.

```bash
python scripts/build_skill_packages.py
python -m unittest discover -s tests -v
python -m unittest discover -s tests/runtime -v
```

See [platform adapters](adapters/README.md) and the [compatibility matrix](docs/agent-compatibility.md). A portable skill is not itself a browser, CRM, or messaging integration; each host must supply and verify its own tools.

## Cost and provider policy

The current MVP does not require Apify or any paid scraping API. [Apify remains frozen and disabled](integrations/apify/README.md). Use only search/browser capabilities already available in the host agent, permitted public sources, official websites, or user-provided files. Do not activate paid services or substitute paid scraping providers without explicit approval.

## Local runtime

The optional Python runtime validates evidence-backed JSON records, exports spreadsheet-friendly CSV, prepares duplicate-review files, and reports customer/workforce status counts separately. It does not perform web discovery, contact people, or provide persistent CRM. See [runtime instructions](runtime/README.md).

## Human control

Research, enrichment, qualification, and drafts may be prepared within the available permissions. No external messages are sent. In the current runtime, contact eligibility and contact-event recording are hard-blocked because a trusted host-side human-approval verifier is not yet implemented; agent-supplied approval fields cannot unlock the gate. Publishing, purchases, paid services, and consequential account actions remain separately approval-gated. Contact status and opt-outs must be respected.

## Portability

Skills are portable instruction files, not automatically installed executable integrations. Each host agent must use its supported import and tool mechanisms. Never claim a skill or integration is installed unless the host confirms it.
