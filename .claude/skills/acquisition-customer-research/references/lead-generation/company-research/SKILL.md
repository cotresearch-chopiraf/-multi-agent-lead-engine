---
name: company-research
description: Research a business using public, approved sources and produce evidence-backed company profiles.
version: 0.1.0
mode: portable
---

# Company Research

## Purpose
Enrich candidate businesses with relevant evidence for a specific offer, without inventing needs or treating weak signals as facts.

## Inputs
- Candidate lead record.
- Business profile and offer.
- Approved public sources.

## Workflow
1. Confirm company identity and canonical website/domain.
2. Review the company's own website and approved public business pages.
3. Extract relevant services, locations, customer segments, public contact channels, and recent business signals.
4. If using reviews, quote short relevant excerpts with source/date and distinguish customer opinion from verified fact.
5. Map each observed signal to a potential business need, label confidence, and include counter-evidence.
6. Update the lead with concise evidence and source references.

## Output
An evidence-backed company brief with observed facts, possible needs, confidence, and citations/source URLs.

## Guardrails
- Never infer a private individual's traits or sensitive information.
- Do not state a suspected pain point as fact.
- Do not fabricate website details, reviews, or source dates.

## Acceptance checks
- [ ] Every material claim is traceable to a source.
- [ ] Facts and hypotheses are separated.
- [ ] Research is relevant to the campaign offer.
