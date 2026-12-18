# Architecture

## Principle
One shared engine, many isolated business workspaces. Skills define workflows; adapters translate those workflows to an agent's capabilities; integrations provide optional data or action access.

## Layers
1. **Business workspace** — positioning, offer, target profile, geography, exclusions, language, and approved channels.
2. **Campaign** — a dated objective, source plan, qualification rubric, volume cap, and review policy.
3. **Portable skills** — discovery, enrichment, verification, qualification, messaging, CRM, and analytics.
4. **Adapters** — Muse, ChatGPT, Claude Code, Codex, or any agent that can read instructions and call tools.
5. **Integrations** — Apify, web search, email validation, Gmail/SMTP, CRM, and other providers. Provider use is optional and requires configuration.
6. **Evidence store** — lead records, source URLs, timestamps, evidence snippets, decisions, and audit trail.

## Standard lifecycle
`business_profile -> campaign -> source_plan -> discovered -> enriched -> verified -> qualified -> reviewed -> drafted -> approved -> sent -> replied -> opportunity -> won/lost`

Not every record reaches every stage. Preserve stage history; never overwrite evidence with assumptions.

## Workspace isolation
Use a separate workspace identifier and storage namespace per business. Each campaign belongs to exactly one workspace. Credentials are scoped to provider/account and workspace. Cross-workspace reporting may aggregate counts but must not expose contact-level data by default.

## Provider neutrality
Skills must not assume Apify, Google Maps, Gmail, or any single LLM. Each integration adapter declares capabilities, required credentials, costs, rate limits, data returned, and known limitations. A workflow should degrade gracefully when a provider is absent.

## Human approval gates
Human approval is required before sending messages, initiating paid data collection, exporting personal data, or changing campaign targeting/volume materially. The default mode is research and drafting only.
