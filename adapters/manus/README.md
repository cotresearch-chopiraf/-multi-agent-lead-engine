# Manus Adapter

Manus supports importing Skills from `.skill` files, `.zip` archives, folders, and public GitHub repositories that contain a root `SKILL.md`.

## Build and import

1. Run `python scripts/build_skill_packages.py`.
2. Use the generated `dist/acquisition-engine.skill` archive (CI also publishes it as a workflow artifact).
3. In Manus, open **Skills** → **+ Add** → **Upload a skill**, then upload the archive.
4. Confirm that the imported skill appears in the Skills list and invoke it from a conversation.

The archive contains the orchestrator at its root plus the full canonical acquisition pack, runtime, and prospect schema. Import success confirms package ingestion only; it does not prove that web research, local Python execution, CRM persistence, or outreach tools are available.

Official import guide: https://help.manus.im/en/articles/14753565-how-to-share-and-use-skills-in-manus

Apify and paid scraping remain disabled. Sending, publishing, spending, and commitments still require explicit campaign-specific approval.
