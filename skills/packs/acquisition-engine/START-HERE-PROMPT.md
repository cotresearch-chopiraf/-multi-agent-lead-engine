# Acquisition Engine — User Prompt Template

Copy this prompt into the host agent after loading the acquisition skills. Replace only the bracketed parts that matter.

```text
Run the Acquisition Engine for this objective:

What I want to find:
[customers / companies / buyers / distributors / partners OR workers / employees / freelancers / specialists]

Field / industry:
[the field or industry]

Offer or role:
[what I sell / the actual role or capability needed]

Target location:
[city, country, remote, or leave open]

Important requirements:
[the criteria that matter; write "use only what is stated" if none]

Target quantity or research depth:
[number of records or a sensible first research batch]

Constraints:
[budget = no paid tools unless I explicitly approve; sources, exclusions, language, etc.]

Execution instructions:
1. Determine the correct target path automatically.
2. Read the relevant workspace files and acquisition skills; do not ask onboarding questions.
3. Inspect your actual search, browsing, file, and storage tools before starting.
4. If no workspace/campaign ID exists, create one internally.
5. Search permitted public sources, open evidence pages, and create source-backed records.
6. Keep unknown information unknown; do not invent emails, phone numbers, fit scores, or intent.
7. Qualify using only explicit criteria. Do not invent weights or thresholds.
8. Produce a structured CSV/JSON result and a concise report with source links.
9. Prepare outreach drafts only if useful. Do not send, publish, spend, or contact anyone without my separate explicit approval.
10. Report exactly what you searched, verified, created, and could not do.
```

## Short-form prompt

"Find [target type] in [field] for [offer or role] in [location]. Use the Acquisition Engine skills. Search and verify real public evidence, qualify only against stated criteria, create structured records with source URLs and dates, and report limitations. Do not use paid services or contact anyone."
