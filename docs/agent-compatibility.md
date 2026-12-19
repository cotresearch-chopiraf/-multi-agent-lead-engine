# Agent Compatibility Matrix

The canonical acquisition workflow is platform-neutral. Native packaging is generated from `skills/packs/acquisition-engine/`; each host still supplies its own tool environment.

| Host | Native discovery / import | Instructions compatible | Tool execution | Verification status |
|---|---|---|---|---|
| OpenAI Codex | Project skills in `.agents/skills/` | Agent Skills format | Depends on configured local tools/MCP | Generated package structure and runtime tests pass in CI; live host discovery has not yet been exercised in a Codex session |
| Claude Code | Project skills in `.claude/skills/` | Agent Skills format | Depends on configured local tools/MCP | Generated package structure and runtime tests pass in CI; live host discovery has not yet been exercised in a Claude Code session |
| Manus | Upload `.skill` / ZIP, import public GitHub skill repo | Agent Skills-style `SKILL.md` with YAML frontmatter | Depends on Manus tools and workspace permissions | Archive build is CI-tested; import and execution require a live Manus session |
| Meta Muse consumer app | Upload `MUSE-ACQUISITION-PLAYBOOK.md` as context | Can follow Markdown operating reference | Depends on available app tools/connectors | Handoff documented; permanent arbitrary SKILL.md installation is not documented |
| Muse Code | Native `.agents/skills/<skill-id>/SKILL.md` project skill root | Agent Skills-style skills | Depends on CLI and configured tools | Adapter guidance only; no live host test |
| ChatGPT (non-Codex) | Depends on current product skill/plugin mechanisms | Can follow supplied instructions | Only connected tools are executable | Not equivalent to Codex native discovery; no end-to-end test |
| Other agent hosts | Use their documented import/discovery mechanism or a thin adapter | Usually portable Markdown, not guaranteed | Depends on host tools, policy, and permissions | Must be validated per host/version |

## Portability contract

1. Canonical acquisition logic, qualification rules, schemas, and safety boundaries are maintained once in `skills/packs/acquisition-engine/`.
2. Generated host copies must remain byte-for-byte identical to their canonical `SKILL.md` sources.
3. Platform adapters may describe installation, invocation, and tool capability differences; they must not silently fork business logic.
4. A host must pass four separate gates: file-format compatibility, skill discovery/import, required tool availability, and a real end-to-end acceptance test.
5. Never claim that a host is supported end-to-end merely because it can read Markdown or import a package.

## Build and validate

```bash
python scripts/build_skill_packages.py
python -m unittest discover -s tests -v
python -m unittest discover -s tests/runtime -v
```

## Official references

- Codex skills: https://learn.chatgpt.com/docs/build-skills
- Claude Code skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Manus skill sharing/import: https://help.manus.im/en/articles/14753565-how-to-share-and-use-skills-in-manus
- Meta Muse skills: https://www.meta.com/help/superintelligence/2797651547267109/
- Meta Muse artifacts: https://www.meta.com/help/superintelligence/2074655449783957/
- Muse Code: https://dev.meta.ai/docs/muse-code/extending
