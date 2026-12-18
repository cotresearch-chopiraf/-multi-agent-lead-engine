---
name: customer-research
description: Discover and research customer-side organizations by coordinating the retained lead-generation skills under the unified acquisition contract.
version: 1.0.0
mode: portable
---

# Customer Research

## Purpose

Provide the customer-side specialist path for the unified Acquisition Engine. Reuse the repository's existing lead-generation capabilities rather than duplicating or discarding them.

## Required reading

- `../EXECUTION-CONTRACT.md`
- `../acquisition-orchestrator/SKILL.md`
- `../../lead-generation/lead-discovery/SKILL.md`
- `../../lead-generation/company-research/SKILL.md`

Load `../../lead-generation/google-maps-prospecting/SKILL.md` only when local business discovery is relevant and the host provides a permitted way to use it.

## Workflow

1. Confirm target_type is `customer` and use the current confirmed offer / business profile.
2. Apply the unified execution contract: inspect real tools, build a source plan, and create workspace/campaign IDs internally if absent.
3. Use lead-discovery to find candidate organizations from permitted sources.
4. Use company-research to inspect official business pages and relevant public evidence.
5. Capture canonical source URLs, UTC observation timestamps, claims, evidence notes, and verification state for each material fact.
6. Separate observed company facts from hypotheses about potential needs. Do not claim purchase intent without direct evidence.
7. Deduplicate conservatively and map each record to the unified prospect schema.
8. Qualify using the customer section of target-qualification. Use legacy lead-qualification scoring only when the campaign already contains an explicit approved rubric with weights and thresholds.
9. Return structured records, evidence gaps, source coverage, and review recommendations.

## Output

Customer prospect records and a campaign report with source provenance, observed facts, potential needs (clearly labeled as hypotheses), qualification evidence, unknowns, and limitations.

## Guardrails

- Do not invent an offer, customer need, decision-maker, contact details, score, or purchase intent.
- Do not use a legacy score if its rubric is missing or unapproved.
- Do not treat a public listing as permission to contact.
- Do not send messages or use paid scraping providers.
- Preserve the legacy lead-generation skills; this skill coordinates them rather than replacing them.

## Acceptance checks

- [ ] Customer path selected and target_type preserved.
- [ ] Existing lead-discovery and company-research skills used where applicable.
- [ ] Real source pages inspected, not just snippets.
- [ ] Facts and hypotheses separated.
- [ ] Qualification uses explicit approved criteria only.
- [ ] Structured records preserve source URLs and observation times.
