# Claude Code Adapter

This repository includes project-native Skills under `.claude/skills/`. Claude Code discovers project skills from that directory.

## Use

1. Open the repository root in Claude Code.
2. Confirm the acquisition engine and specialist skills appear in the available skill list.
3. Invoke the acquisition engine skill or let Claude Code select it when relevant.
4. Read the root `AGENTS.md` for repository-wide operating guidance.
5. Confirm actual search, page-reading, file, and messaging tools before promising execution.

The generated files are copies of canonical sources under `skills/packs/acquisition-engine/`. After editing canonical skills, run `python scripts/build_skill_packages.py` and commit the regenerated directories.

Skill discovery does not grant browser, network, filesystem, CRM, or messaging capabilities that are not configured. Start in research_only mode; sending or other external actions remain approval-gated.

Official reference: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
