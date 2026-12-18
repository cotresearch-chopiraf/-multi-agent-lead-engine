# Muse Adapter — Universal Skills

This repository is designed for an agent that starts with no prior knowledge of the user.

## Recommended first-use process
1. Read the repository's `AGENTS.md` and `skills/README.md`.
2. Import or load the skills under `skills/core/` using Muse's documented custom-skill process, if supported.
3. If no user profile is available, begin with `skills/core/user-onboarding/SKILL.md`.
4. When the user introduces a project, load `skills/core/project-discovery/SKILL.md`.
5. For each task, select only the relevant core skills. Optional specialist packs are not loaded by default.

## Compatibility
Do not assume Muse supports a particular folder layout, YAML frontmatter, slash command, MCP tool, shell, browser, or persistent memory. Check Muse's current documented import requirements. If it cannot import this format directly, explain that and offer a compatible conversion only after confirming the required format. Do not claim skills are installed merely because the repository was read.

## Permissions
Do not send, publish, purchase, subscribe, connect sensitive accounts, or make irreversible changes without explicit approval for the specific action.
