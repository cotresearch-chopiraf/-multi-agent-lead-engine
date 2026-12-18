# Muse Adapter — Acquisition Engine

## Purpose

This adapter explains how to use this repository as a specialist acquisition capability inside Muse. It supports only:

- Customer acquisition: finding and qualifying organizations, buyers, distributors, partners, and business contacts.
- Workforce acquisition: finding and researching professionals for a defined role or capability need.

It is not a universal assistant and does not require a personal user profile or onboarding interview.

## Important compatibility status

The repository contains portable Markdown skills. The repository alone cannot prove that a particular Muse version can import this folder, discover these skills automatically, or expose the tools needed to execute them.

**Import compatibility: UNVERIFIED.** Do not describe the pack as installed until Muse itself confirms that it has loaded the skills. Do not assume a slash-command format, plugin API, MCP support, browser, shell, persistent storage, or a particular skills directory.

Use `IMPORT.md` to check the host's actual import mechanism. If Muse accepts Markdown skill files, load the pack entry point and the selected specialist skills. If Muse requires another manifest or packaging format, convert only after obtaining a real example or official format specification.

## Runtime entry point

1. Load `AGENTS.md`.
2. Load `skills/packs/acquisition-engine/README.md`.
3. Load `skills/packs/acquisition-engine/EXECUTION-CONTRACT.md`.
4. Load `skills/packs/acquisition-engine/acquisition-orchestrator/SKILL.md`.
5. Select the customer or workforce path from the user's request.
6. Load only the specialist skills required for that path.
7. Follow the tool-discovery and execution contract before claiming research has been performed.

## What the host agent must have

At minimum, the host needs a permitted way to search public information and read the resulting pages. To complete the full workflow it also needs a way to create or update structured files/records (or return downloadable structured output).

Email, messaging, CRM, paid data providers, and automated contact are optional capabilities, not prerequisites for research. Sending remains disabled unless the user explicitly approves the campaign, audience, channel, and action.

If a capability is missing, complete the portions that are possible and state the exact blocker. Never simulate a search, invent results, or claim an unavailable integration exists.

## Cost and safety

Apify and paid scraping APIs are frozen for this MVP. Do not request tokens, activate trials, run paid services, or substitute another paid provider without explicit approval. Use only host-native tools already available, permitted public sources, official websites, and user-provided files.

Public visibility is not consent to contact. Respect source terms, privacy rules, data minimization, opt-outs, and access controls.
