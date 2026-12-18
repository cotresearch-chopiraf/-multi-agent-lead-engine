# Muse Import and Compatibility Check

**Status: pending verification in Muse.** This guide deliberately does not invent Muse import steps.

## A. Inspect the actual Muse import mechanism

In Muse, locate its documented custom skills / knowledge / agent capability import flow. Confirm from the interface or official documentation:

- Whether it accepts a GitHub repository, ZIP archive, folder, or individual Markdown files.
- Whether it recognizes `SKILL.md` files and YAML frontmatter.
- Whether it supports nested folders and linked skill references.
- Whether it has a maximum file size or required manifest.
- Whether skills are loaded persistently or must be attached to each conversation.
- Whether it exposes web search, page browsing, file creation/export, and persistent record storage.

Do not guess if any item is unclear. Record the exact Muse version and evidence (screen, documentation link, or import confirmation).

## B. Load the smallest useful pack

If Muse accepts this repository's Markdown skills:

1. Load `AGENTS.md`.
2. Load `skills/packs/acquisition-engine/README.md`.
3. Load `skills/packs/acquisition-engine/EXECUTION-CONTRACT.md`.
4. Load `skills/packs/acquisition-engine/acquisition-orchestrator/SKILL.md`.
5. Load either the customer or workforce specialists required by the task.

Do not load both paths unless the user requests both. Keep each campaign and target type separate.

If Muse does not accept the directory structure, do not manually paste every file and call that an import. Obtain a valid Muse skill example or official format description, then create a tested adapter format.

## C. Run the capability handshake

Ask Muse to report, without performing external actions:

- Which of the listed skills it can read.
- Which public search and page-reading tools are actually available.
- Whether it can create files and in which formats.
- Whether it can persist campaign records between conversations.
- Which actions require user approval.
- Which capabilities are unavailable.

The agent must distinguish "skill instructions loaded" from "tool capability available".

## D. Run acceptance tests

Use the two scenarios under `tests/acquisition-engine/`:

- Customer prospecting.
- Workforce sourcing.

A passing run must show real source URLs and observation dates for any claimed discovery, preserve unknowns, produce structured records, and report tool limitations. A plan-only response is not a successful execution test.

## E. Status labels

Use these labels precisely:

- `NOT_IMPORTED`: Muse has not confirmed loading the skill files.
- `INSTRUCTIONS_LOADED`: Muse confirms it can read the selected skills.
- `TOOLS_VERIFIED`: the required search/read/export tools were actually exercised.
- `SCENARIO_PASSED`: an acceptance scenario completed and passed its checks.
- `BLOCKED`: a specific missing capability prevents a required step.

Never upgrade a status based on assumptions or on another agent's ability.
