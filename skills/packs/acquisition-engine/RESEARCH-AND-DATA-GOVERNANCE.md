# Research and Data Governance

This policy applies across customer and workforce acquisition. It supplements the Execution Contract and specialist skills; it does not merge the two pipelines.

## Evidence, claims, and traceability

- Separate directly observed facts, claims made by a source/person, analytical hypotheses, conflicting evidence, and unknowns.
- Every material claim must link to a canonical source URL, UTC observation timestamp, concise claim/evidence note, and verification state.
- Search snippets are discovery leads only. Do not mark a claim verified until the source page or permitted primary record has actually been inspected.
- Preserve source history when a claim changes. Never silently replace contradictory evidence.
- Use the existing verification states: source_observed, corroborated, candidate_stated, conflicting, unverified, unknown.

## Professional privacy and candidate fairness

- For workforce research, collect only public, job-relevant professional information necessary for the defined role.
- Do not seek, infer, store, rank, or use sensitive/protected traits or personal-life details, including proxies.
- Apply the same job-related criteria consistently. Do not rank candidates using popularity, follower counts, school prestige alone, demographic proxies, or unrelated social activity.
- Explain evidence gaps and uncertainty; route ambiguous or consequential assessments to human review. Never make the hiring decision.

## Contact suppression and approvals

- Maintain a durable Do Not Contact / suppression state across campaigns and channels, including the reason category, source of request, and timestamp where lawfully retainable.
- Check suppression immediately before preparing any contact action and again before any approved send.
- An opt-out, explicit refusal, or negative response blocks further promotional follow-up unless a new lawful basis and explicit user instruction are established.
- Public visibility or a published business email is not consent.
- Research and drafts do not by themselves authorize sending. First-touch automation may run only for a campaign explicitly enabled by its owner and only when the host enforces the owner's configurable deployment/account sending limit, shared account counter, suppression checks, and real pause controls. Do not hardcode a universal limit or fallback. Incoming replies remain drafts for the user to send. Contact-list preparation/export never triggers sending. Any follow-up or negotiation commitment outside owner-defined boundaries must be escalated.
- Never erase suppression history merely to make a record eligible again.

## Data minimization, retention, and deletion

- Store only fields necessary for the stated campaign purpose. Keep customer commercial data and workforce professional data logically and access-control separated.
- Define a purpose-based retention period before persistent collection when the host system supports it. Do not invent a universal duration.
- When the purpose ends, or a valid deletion request applies, delete or anonymize data where required and permitted; retain only the minimum suppression evidence needed to honor the request and legal obligations.
- Record retention/deletion actions as auditable events. Do not claim deletion or persistence unless the storage tool confirms it.
- Exports must inherit the same access, retention, and deletion controls as source records.

## Tool and source limitations

- Inspect actual available tools and their permissions before use. A skill description is not proof that a connector or API is available.
- Report failed, partial, or unavailable tools honestly. Do not simulate search results or claim a page was inspected when it was not.
- Email syntax validation or MX lookup does not prove that a mailbox exists, is monitored, belongs to the intended person, or consents to contact. Label each verification method precisely.
- Prefer official APIs, official business websites, and permitted public directories. For local business discovery, use authorized Places/business search capabilities rather than prohibited Google Maps scraping.
- Never bypass login walls, CAPTCHA, paywalls, access controls, rate limits, or platform terms. Paid scraping providers remain disabled unless separately authorized.

## Customer/workforce separation

- Keep separate workspaces/campaigns, records, access permissions, qualification criteria, suppression context, and analytics for customer and workforce acquisition.
- Shared infrastructure is acceptable only when logical isolation and authorization are enforced.
- Never combine customer and candidate metrics into one funnel or conversion rate.
