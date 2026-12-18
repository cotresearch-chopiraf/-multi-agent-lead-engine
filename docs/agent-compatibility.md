# Agent Compatibility Matrix

| Agent | Portable instructions | Native packaging | Tool execution |
|---|---|---|---|
| Muse AI | Read `AGENTS.md` and skill Markdown | Requires validation against Muse's current skill format | Depends on connected Muse tools |
| ChatGPT | Can follow supplied instructions | Depends on available product/skill integrations | Only connected tools are executable |
| Claude Code | Can follow repository instructions | Use current Claude Code skill conventions | Local tools and configured MCPs |
| Codex | Can follow `AGENTS.md` | Use current Codex Agent Skills conventions | Depends on configured tools |

This matrix is intentionally conservative. Compatibility means the instructions can be reused; it does not mean every agent can run every integration. Update this document only after a reproducible test with the named agent and tool configuration.
