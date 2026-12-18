# Muse AI Adapter

This repository is written for an agent that may know nothing about the user or their previous conversations.

## First use
1. Give Muse the repository URL and ask it to read `AGENTS.md` and `skills/README.md`.
2. Start with `skills/user-onboarding/SKILL.md` if no verified user profile exists.
3. Use `skills/project-discovery/SKILL.md` each time the user introduces a project.
4. Load only the specialized skills needed for the current task. Lead-generation skills apply only when the user asks for lead-generation work.
5. If Muse supports native custom skills, follow its documented import format. Do not invent a Muse skill format or claim installation without confirmation from Muse.

## Tool and permission limits
Before enabling a tool, verify Muse's actual connector/API support. Do not assume Claude Code slash commands, MCP tools, local shell access, browser automation, or persistent memory exist in Muse. If an integration is unavailable, explain the limitation and offer a manual handoff.

Keep research_only as the default for prospecting. Apify remains frozen/disabled. Do not activate paid APIs, subscriptions, actors, or replacement scraping services without the user's explicit approval. Never send messages, publish, spend money, or make irreversible changes without explicit approval.
