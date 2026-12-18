# Universal Multi-Agent Skills

A vendor-neutral collection of reusable AI-agent skills for working with a user across many kinds of projects. The core skills are domain-independent: they help an agent understand the user, discover projects, research, plan, create, analyze, troubleshoot, execute authorized work, and preserve knowledge.

The repository may also contain optional specialist skill packs. These are never assumed to describe the user or their projects, and must only be loaded when the user's current task requires them.

## Core principles
- Assume a new agent knows nothing about the user or previous conversations.
- Learn the user's working preferences progressively; do not invent profile details.
- Discover each project from the user's explanation and keep projects separate.
- Use only relevant skills for the current task; do not load or apply every skill automatically.
- Distinguish facts, assumptions, recommendations, and approved decisions.
- Be honest about tool access and what was actually completed.
- Research and draft freely within available permissions; obtain explicit approval before external or irreversible actions.
- Keep the core skills portable across Muse, ChatGPT, Claude Code, Codex, and other agents, subject to each host's actual import format and capabilities.

## Repository structure
- `skills/core/`: domain-independent skills intended for regular use across projects.
- `skills/packs/`: optional specialist skills for particular types of work.
- `adapters/`: host-specific usage guidance.
- `templates/`: blank reusable templates; never treat examples as user facts.
- `docs/`: architecture, safety, and compatibility guidance.

## First use
1. Read [AGENTS.md](AGENTS.md).
2. Read [Core skill catalog](skills/README.md).
3. Start with `skills/core/user-onboarding/SKILL.md` if no user profile has been confirmed.
4. When the user introduces a project, use `skills/core/project-discovery/SKILL.md`.
5. Select only the skills needed for the task.

## Important
These files are portable skill instructions, not proof of native installation or executable integrations. Each agent must follow its own documented skill-import process. Never claim installation unless the host confirms it. Optional providers and paid services must not be activated without explicit user approval.
