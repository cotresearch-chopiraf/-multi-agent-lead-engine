# Muse AI Adapter

Use the root `AGENTS.md` and load each selected `skills/<name>/SKILL.md` as a reusable Muse instruction/skill. If Muse supports custom skills, register the skill folder or translate its instructions into Muse's native format while keeping this repository canonical.

Before enabling a tool, verify Muse's actual connector/API support. Do not assume Claude Code slash commands, MCP tools, or local shell access exist in Muse. If an integration is unavailable, return a manual handoff. Keep research_only as the default.
