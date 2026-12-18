# Codex Adapter

This repository includes project-native Agent Skills under `.agents/skills/`. Codex discovers project skills from that directory.

## Use

1. Open the repository root in Codex.
2. Confirm that the following skills appear in the skill list: `$acquisition-engine`, `$acquisition-customer-research`, `$acquisition-workforce-sourcing`, and the specialist skills.
3. Invoke `$acquisition-engine` or let Codex select it from the task.
4. The root `AGENTS.md` remains the repository-wide operating guidance.
5. Confirm actual search, page-reading, file, and messaging tools before promising execution.

The generated files are copies of canonical sources under `skills/packs/acquisition-engine/`. After editing canonical skills, run `python scripts/build_skill_packages.py` and commit the regenerated directories.

Codex skill discovery does not grant Apify, Gmail, browser, network, or filesystem capabilities that are not configured. Start in research_only mode; sending or other external actions remain approval-gated.

Official reference: https://learn.chatgpt.com/docs/build-skills
