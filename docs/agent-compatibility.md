# Agent Compatibility Matrix

| Host | Portable instructions | Native packaging / handoff | Tool execution |
|---|---|---|---|
| Meta Muse app | Can read uploaded Markdown playbook files as task context | Meta documents its app skills as built-in; no user-facing `SKILL.md` installer is documented. Use `adapters/muse/MUSE-ACQUISITION-PLAYBOOK.md` as an uploaded operating reference. | Depends on tools and connectors available in the user's Muse session; must be verified there. |
| Muse Code | Supports standard skill instructions | Official project skill root: `.agents/skills/<skill-id>/SKILL.md`; also discovers repo-local `.codex/skills` and `.claude/skills`. | Use Muse Code CLI validation and installed local/MCP tools. |
| ChatGPT | Can follow supplied instructions | Depends on available product/skill integrations | Only connected tools are executable. |
| Claude Code | Can follow repository instructions | Use current Claude Code skill conventions | Local tools and configured MCPs. |
| Codex | Can follow `AGENTS.md` | Use current Codex Agent Skills conventions | Depends on configured tools. |

Do not conflate the consumer Meta Muse app with Muse Code. A Markdown playbook uploaded to the Muse app is task context, not proof of permanent skill installation. Update this document only after a reproducible test with the named host and tool configuration.

Official references:
- [Meta Muse skills](https://www.meta.com/help/superintelligence/2797651547267109/)
- [Meta Muse artifacts](https://www.meta.com/help/superintelligence/2074655449783957/)
- [Muse Code skill discovery and CLI](https://dev.meta.ai/docs/muse-code/extending)
