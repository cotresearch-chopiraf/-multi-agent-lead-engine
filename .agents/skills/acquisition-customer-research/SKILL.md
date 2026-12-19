---
name: customer-research
description: Discover and research customer-side organizations by coordinating the retained lead-generation skills and permitted social discovery channels under the unified acquisition contract.
version: 1.1.0
mode: portable
---

# Customer Research

## Purpose

Provide the customer-side specialist path for the unified Acquisition Engine. Reuse the repository's existing lead-generation capabilities rather than duplicating or discarding them.

## Required reading

- `references/EXECUTION-CONTRACT.md`
- `references/RESEARCH-AND-DATA-GOVERNANCE.md`
- `../acquisition-engine/SKILL.md`
- `references/lead-generation/lead-discovery/SKILL.md`
- `references/lead-generation/company-research/SKILL.md`

Load `references/customer-research/INSTAGRAM-PROSPECTING.md` when Instagram is relevant to the offer, target market, or requested source mix. Load `references/lead-generation/google-maps-prospecting/SKILL.md` only when local business discovery is relevant and the host provides a permitted way to use it.

## Workflow

1. Confirm target_type is `customer` and use the current confirmed offer / business profile.
2. Apply the unified execution contract: inspect real tools, build a source plan, and create workspace/campaign IDs internally if absent.
3. Use lead-discovery to find candidate organizations from permitted sources.
4. Use company-research to inspect official business pages and relevant public evidence.
5. When relevant and available, use the dedicated Instagram prospecting workflow to inspect permitted public business profiles and content. Treat Instagram as an additional source, not a replacement for independent business verification.
6. Capture canonical source URLs, UTC observation timestamps, claims, evidence notes, and verification state for each material fact.
7. Separate observed company facts from hypotheses about potential needs. Do not infer paid-ad performance from organic posts or claim purchase intent without direct evidence.
8. Deduplicate conservatively and map each record to the unified prospect schema.
9. Qualify using the customer section of target-qualification. Use legacy lead-qualification scoring only when the campaign already contains an explicit approved rubric with weights and thresholds.
10. Return structured records, evidence gaps, source coverage, and review recommendations.

## Output

Customer prospect records and a campaign report with source provenance, observed facts, potential needs (clearly labeled as hypotheses), qualification evidence, unknowns, and limitations.

## Guardrails

- Do not invent an offer, customer need, decision-maker, contact details, score, or purchase intent.
- Do not use a legacy score if its rubric is missing or unapproved.
- Do not treat a public listing or social profile as permission to contact.
- Do not send messages or use paid scraping providers.
- Follow the Instagram module's capability gate and platform restrictions; no scraping or automated engagement.
- Preserve the legacy lead-generation skills; this skill coordinates them rather than replacing them.

## Acceptance checks

- [ ] Customer path selected and target_type preserved.
- [ ] Existing lead-discovery and company-research skills used where applicable.
- [ ] Real source pages inspected, not just snippets.
- [ ] Instagram used only when an actual permitted capability exists.
- [ ] Facts, hypotheses, counter-evidence, and unknowns separated.
- [ ] Qualification uses explicit approved criteria only.
- [ ] Structured records preserve source URLs and observation times.
