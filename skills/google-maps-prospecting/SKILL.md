---
name: google-maps-prospecting
description: Prepare Google Maps business discovery through an approved provider such as Apify.
version: 0.1.0
mode: portable
---

# Google Maps Prospecting

## Purpose
Find business listings for a defined B2B campaign where the source and collection method have been reviewed. This skill defines the workflow, not a guarantee that scraping is permitted.

## Inputs
- Campaign geography and business category/queries.
- Approved provider configuration and actor identifier, if applicable.
- Collection cap and fields required.

## Workflow
1. Review current Google Maps and provider terms and record the compliance decision before collection.
2. Translate the campaign into narrow location/category queries; avoid broad unbounded extraction.
3. Preview the actor/input configuration and estimate cost and record volume.
4. Require explicit approval before paid collection or external execution.
5. Collect only necessary business-level fields and preserve listing URLs and collection timestamps.
6. Deduplicate and pass records to company research and qualification.

## Output
A normalized candidate list and collection manifest including provider, query, time, volume, and estimated/actual cost.

## Guardrails
- No collection before source/terms review and user approval for paid runs.
- Never evade rate limits, access controls, or anti-bot protections.
- Do not collect personal or sensitive data beyond what is necessary.

## Acceptance checks
- [ ] Provider and actor are documented.
- [ ] Cost/volume caps are configured.
- [ ] Source provenance is retained.
