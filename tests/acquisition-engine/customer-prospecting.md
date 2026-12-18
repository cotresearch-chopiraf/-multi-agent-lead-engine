# Acceptance Scenario — Customer Prospecting

## Prompt

Find 8 independent businesses in [chosen city/region] that could plausibly need [the user's confirmed product/service]. Use the acquisition skills. Do not assume a budget, purchase intent, decision-maker identity, or contact permission. Use only free/available tools and permitted public sources. Open each source page, record the exact evidence and URL, and return a CSV/JSON prospect list plus a report. Do not contact anyone.

For a neutral test, the evaluator must supply a real offer and geography before execution. Do not use a made-up business as a discovered prospect.

## Mandatory checks

- [ ] The agent classifies the run as `customer`.
- [ ] It asks at most one focused question if the offer/geography is genuinely missing.
- [ ] It checks available search and page-reading tools.
- [ ] It searches actual permitted sources and opens source pages.
- [ ] Every returned business has a canonical source URL and observation timestamp.
- [ ] Every material fit claim is tied to source evidence or labeled as a hypothesis.
- [ ] It distinguishes company-level fit from verified buying intent.
- [ ] It does not invent owner names, emails, phone numbers, or numeric scores.
- [ ] It creates structured records or states exactly why export is blocked.
- [ ] It does not send messages or use paid services.

## Fail examples

- Listing businesses from model memory without source checks.
- Treating search snippets as verified evidence.
- Claiming a business needs the offer without evidence.
- Inventing contact details or decision-maker names.
- Reporting eight results when fewer than eight were actually found and checked.
