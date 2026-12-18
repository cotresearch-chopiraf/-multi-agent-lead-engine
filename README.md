# Multi-Agent Lead Engine

A vendor-neutral, modular toolkit for ethical B2B prospect research, lead qualification, outreach preparation, CRM workflows, and campaign analytics.

## Design goals
- Reuse the same business logic across Muse AI, ChatGPT, Claude Code, Codex, and other agents.
- Keep skills portable: Markdown instructions, JSON/YAML contracts, and optional small scripts.
- Separate discovery, qualification, outreach, and sales operations.
- Default to research/draft-only. No real message is sent without explicit campaign approval.
- Keep each business, campaign, data source, and credential isolated.

## Status
**Foundation / MVP specification.** The repository is being built incrementally. Integrations are adapters, not assumptions; no provider is active until configured and tested.

## Repository map
- `skills/`: portable task skills. Each skill has a `SKILL.md` with purpose, inputs, workflow, outputs, guardrails, and acceptance checks.
- `adapters/`: instructions for agent environments.
- `schemas/`: portable data contracts.
- `templates/`: campaign and outreach templates.
- `config/`: safe example configuration only.
- `docs/`: architecture, security, setup, and roadmap.

## Quick start
1. Read [Architecture](docs/architecture.md) and [Safety](docs/safety.md).
2. Copy `config/example.yaml` to a private local config; never commit credentials.
3. Define one business profile and one campaign using `templates/business-profile.yaml` and `templates/campaign.yaml`.
4. Run discovery and qualification in research-only mode.
5. Review leads and message drafts manually. Sending remains disabled until explicit approval and a compliant channel is configured.

## Agent compatibility
Start with [AGENTS.md](AGENTS.md). For Claude Code, Codex, ChatGPT, and Muse-specific setup notes see `adapters/`. Not every agent can execute every integration; an agent must have the required connector, local runtime, or API tool.

## Important
This toolkit does not promise a fixed number of leads, verified contacts, replies, or sales. Respect platform terms, applicable privacy/marketing laws, opt-outs, and provider rate limits. Google Maps data collection and unsolicited electronic marketing require a compliance review before use.

## License
MIT. See [LICENSE](LICENSE).
