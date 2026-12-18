# Muse Adapter

This adapter targets **Meta Muse, the personal AI assistant**, while documenting the separate Muse Code developer product.

## Meta Muse app

- Meta documents its app skills as built-in capabilities, not as arbitrary user-installed `SKILL.md` packages.
- Muse supports Markdown uploads and file/artifact workflows.
- Use [MUSE-ACQUISITION-PLAYBOOK.md](MUSE-ACQUISITION-PLAYBOOK.md) as the single-file handoff. Upload it to a Muse conversation or Library and ask Muse to use it as its operating reference.
- Do not claim permanent skill installation unless Muse confirms a supported mechanism.
- Verify search, page-reading, export, persistence, and connector capabilities in the actual Muse session.

## Muse Code

Muse Code is a separate developer agent. It supports project and user skill roots and documents a native `.agents/skills/<skill-id>/SKILL.md` layout. See [IMPORT.md](IMPORT.md) for the distinction and official commands.

## Important

A playbook is instructions, not an integration. Tool availability and end-to-end execution must be verified in the target host. Apify and paid scraping services remain disabled.
