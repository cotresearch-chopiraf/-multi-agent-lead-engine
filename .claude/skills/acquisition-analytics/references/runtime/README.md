# Acquisition Runtime (local, dependency-free)

The runtime is a deterministic layer for records produced by the host agent. It does **not** perform web search, scrape sites, send messages, or act as a remote CRM. The host agent remains responsible for discovery and evidence collection; this CLI validates and packages those results.

## Requirements

- Python 3.10+
- Standard library only; no package installation or API key required.

## Commands

Run from the repository root:

```bash
python runtime/acquisition_runtime.py validate path/to/records.json
python runtime/acquisition_runtime.py export-csv path/to/records.json exports/prospects.csv
python runtime/acquisition_runtime.py dedupe path/to/records.json exports/unique.json --duplicates exports/duplicates-review.json
python runtime/acquisition_runtime.py analytics path/to/records.json --output exports/funnel-report.json
python -m unittest discover -s tests/runtime -v
```

- `validate` exits 0 on success and 2 when records fail validation.
- `export-csv` writes spreadsheet-friendly UTF-8-with-BOM CSV; nested evidence is retained as JSON text in the `sources` column.
- `dedupe` uses strong identifiers only: organization website domain, a person's public professional URL, or business email. Name-only person matches are never merged. Duplicate candidates are emitted for review.
- `analytics` reports separate customer and workforce counts. It does not calculate conversion rates from missing event history or claim ROI.

## Safety and limitations

- Never put secrets or unnecessary sensitive personal data in record files.
- A `verified` record is not consent to contact.
- The CLI does not send, publish, spend, or connect to external services.
- Persistent CRM, event-history storage, automated discovery, and Muse runtime compatibility remain separate capabilities and must be tested in the host environment.
