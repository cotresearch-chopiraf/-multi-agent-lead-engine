# Acquisition Engine Skill Pack

This pack coordinates one reusable acquisition method for customer prospects and workforce candidates. It extends the existing project; it does not replace the legacy lead-generation pack.

## Start here

1. Read [AGENTS.md](../../../AGENTS.md) and this pack.
2. Read the [Execution Contract](EXECUTION-CONTRACT.md).
3. Read [Research and Data Governance](RESEARCH-AND-DATA-GOVERNANCE.md) for evidence, privacy, suppression, retention, tool limitations, and pipeline separation.
4. Read the [copy-ready start prompt](START-HERE-PROMPT.md).
5. Load the [acquisition orchestrator](acquisition-orchestrator/SKILL.md).
6. Select the target path and load only the relevant specialist skills.

## Choose a target path

- `customer`: find organizations or business prospects relevant to a confirmed offer.
- `workforce`: find professional candidates relevant to a confirmed role or capability need.
- `both`: run separate customer and workforce campaigns only when the user requests both.

## Shared workflow

`brief -> capability check -> source plan -> discovery -> evidence enrichment -> verification -> qualification -> human review -> outreach draft -> approved contact -> reply handling -> CRM -> analytics`

The agent must inspect the tools actually available in its host before discovery. If a required capability is missing, it must report the exact blocker rather than simulate a search or invent records. Create workspace/campaign IDs internally when absent.

## Configurable outreach automation

The skills contain no universal daily send cap. Each deployment owner configures their own sending-account limit and measurement window; all agents sharing that account must use the same authoritative counter and runtime gate. No setting or no verifiable enforcement means no automatic send. Preparing/exporting a contact list does not trigger outreach. First-touch sending may be automated only for explicitly enabled campaigns; replies are analyzed and saved as drafts for the user to send. Hourly inbox monitoring is a requested cadence and is active only when a real scheduler and Gmail connector have been installed and verified. Owners must have real global, project, and prospect pause/resume controls.

## Skills

- [acquisition-orchestrator](acquisition-orchestrator/SKILL.md) — coordinates and executes the full workflow.
- [customer-research](customer-research/SKILL.md) — routes customer discovery and company research through retained lead-generation skills.
- [Instagram Prospecting](customer-research/INSTAGRAM-PROSPECTING.md) — additional compliant discovery path for public business accounts and observable advertising/content opportunities.
- [workforce-sourcing](workforce-sourcing/SKILL.md) — discovers professional talent through job-related public evidence.
- [professional-research](professional-research/SKILL.md) — researches a candidate's public professional qualifications.
- [target-qualification](target-qualification/SKILL.md) — applies distinct customer-fit or job-related candidate criteria.
- [acquisition-outreach](acquisition-outreach/SKILL.md) — prepares lists, supports owner-enabled first-touch sending through a verified host, keeps replies as drafts, and manages evidence-backed outreach events.
- [acquisition-records](acquisition-records/SKILL.md) — maintains separate, auditable pipelines and uses the bundled SQLite-backed local runtime.
- [acquisition-analytics](acquisition-analytics/SKILL.md) — reports separate funnels and descriptive status counts.

## Local record runtime

The [dependency-free Python runtime](../../../runtime/README.md) validates source-backed records, provides a persistent SQLite record store, global suppression, lifecycle and outreach event history, owner-configured account-wide send controls, Gmail orchestration helpers, duplicate review, and separate customer/workforce status counts. It does not discover prospects or connect to Gmail by itself; the target host must inject secure provider operations and verifiers. Tests are in [tests/runtime](../../../tests/runtime/test_acquisition_runtime.py).

## Acceptance tests

- [Test protocol](../../../tests/acquisition-engine/README.md)
- [Customer prospecting scenario](../../../tests/acquisition-engine/customer-prospecting.md)
- [Workforce sourcing scenario](../../../tests/acquisition-engine/workforce-sourcing.md)

A plan-only response does not pass. A successful execution test requires real source-page checks, provenance, structured records, and a report of limitations.

## Provider and safety constraints

Apify is frozen/disabled. No Apify API, MCP, Actors, tokens, paid runs, trials, subscriptions, or paid scraping substitutes in the current MVP. Use only tools already available, permitted public sources, official websites, and user-provided files. Do not bypass access controls or source limits.

Research and drafting do not authorize contact. First-touch automation requires explicit owner enablement plus a configured per-account limit and verified runtime enforcement. Replies remain draft-only; negotiation is restricted to owner-defined commercial boundaries. Respect opt-outs and applicable privacy/employment laws. Instagram prospecting must follow its dedicated workflow and may not infer paid-ad performance from organic posts.


## Enforced controls and portability

Every agent must use the shared Python controls module and one shared SQLite
database for suppression and lifecycle events before it may create
contact-ready output. See [Universal Agent Integration](../../../adapters/universal/AGENT-INTEGRATION.md)
and [Runtime controls](../../../runtime/README.md). If a host cannot execute
Python or share durable storage, it is supported for research and internal prospect-list preparation only;
it must not claim contact eligibility or automatic sending.

The package builder generates Codex and Claude Code native skill directories,
a Manus archive, and a vendor-neutral universal ZIP. Other agent products use
their documented import mechanism; compatibility is verified per host rather
than assumed.
