# Apify Integration Contract

Apify is an optional provider, not a required dependency.

## Before use
- Review the current Apify terms, actor documentation, data source terms, and applicable privacy/marketing requirements.
- Select and pin an actor/version; do not assume actor input/output fields remain stable.
- Show user the query, fields, maximum items, estimated cost, and retention plan.
- Require explicit approval before paid actor runs.

## Credentials
Use `APIFY_TOKEN` from environment/secrets manager. Never commit it.

## Adapter output
Normalize provider output into candidate lead records and preserve actor ID/version, run ID, query, dataset ID, collection timestamp, source URL, and cost when available.

## Safety
Do not bypass CAPTCHA, access controls, or provider/source rate limits. A successful scrape is not proof that marketing contact is lawful or permitted.
