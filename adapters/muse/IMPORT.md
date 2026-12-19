# Muse Compatibility and Handoff

This repository supports two distinct products that share the Muse name. Do not mix their installation procedures.

## A. Meta Muse app (the personal AI assistant)

Meta's current Help Center describes Muse skills as built-in capabilities developed by Meta and says they are automatically available; it does not document a user-facing installer for arbitrary `SKILL.md` files. Muse does support uploaded Markdown files and can read files and create artifacts.

**Supported handoff for this repository:**
1. Upload `MUSE-ACQUISITION-PLAYBOOK.md` to a Muse conversation (or keep it in the Muse Library if available).
2. Ask Muse to read the complete document and use it as the operating reference for customer prospecting and workforce sourcing.
3. Ask it to confirm which actual tools it can use in that session: web search, page reading, file creation/export, persistent storage, and connectors.
4. Run the customer and workforce acceptance scenarios. Require real opened source pages, source URLs, timestamps, structured records, and truthful blocker reporting.
5. Do not call this a permanent installed skill unless Muse explicitly confirms a supported reusable mechanism. The playbook can be referenced in later tasks from the Library if Muse can access it.

Suggested first message:

> Read the uploaded MUSE-ACQUISITION-PLAYBOOK.md completely. Use it as the operating procedure for customer prospecting and workforce sourcing. Do not merely summarize it or give me a plan: when I give you a campaign brief, perform the research with the tools actually available, open source pages, create evidence-backed records and files where supported, and report exactly what you did. First tell me which capabilities you can actually use in this session. Do not contact anyone or spend money without my separate approval.

Official references:
- [How Muse works with skills](https://www.meta.com/help/superintelligence/2797651547267109/)
- [How to use Muse with artifacts](https://www.meta.com/help/superintelligence/2074655449783957/)

## B. Muse Code (Meta's developer agent)

Muse Code is a separate developer product. Its official documentation says it discovers project skills under `<repo>/.agents/skills/<skill-id>/SKILL.md` and also scans repo-local `.codex/skills` and `.claude/skills`. It documents commands including:

```bash
muse skills list
muse skills validate ./my-skill
muse skills install ./my-skill --scope user
muse skills enable <skill-id> --scope project
```

For Muse Code, create a native project-skill adapter under `.agents/skills/` and validate it with the installed Muse Code CLI. Do not claim this adapter works in the consumer Muse app.

Official reference:
- [Muse Code: Extending and automating](https://dev.meta.ai/docs/muse-code/extending)

## Status labels

- `PLAYBOOK_READY`: the single Markdown handoff file exists in the repository.
- `UPLOADED_TO_MUSE`: user or Muse confirms the file is present in the Muse conversation/Library.
- `TOOLS_VERIFIED`: actual search/read/export capabilities have been exercised in Muse.
- `SCENARIO_PASSED`: a full acceptance scenario completed with evidence and structured output.
- `BLOCKED`: a specific capability or permission prevents a required step.

Never upgrade a status based on another agent's test or an assumed import path.


## Runtime enforcement boundary

The universal package contains the shared Python validator, SQLite record store,
global suppression ledger, lifecycle controls, and owner-configurable outreach
policy module. The consumer Muse app's Markdown handoff is not itself an
executable runtime. It may prepare and export contact lists without sending.
Automatic first-touch email requires a host that can execute the bundled Python
runtime, share one durable SQLite database across agents, protect trusted owner
and provider-verification callbacks, reconcile the account's Sent mailbox, and
enforce pause state at the actual send boundary. If any of these are missing,
automatic sending remains disabled. Replies must be saved as drafts for the
user to send. Hourly inbox monitoring requires a real, verified scheduler and
Gmail connector; the playbook alone does not install either.
