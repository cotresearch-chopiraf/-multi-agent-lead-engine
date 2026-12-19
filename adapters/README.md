# Platform Adapters

The acquisition workflow is vendor-neutral. Canonical instructions live in `skills/packs/acquisition-engine/`; platform directories are generated delivery packages, not independent forks.

## Supported delivery paths

| Host | Native discovery / import | Package status |
|---|---|---|
| OpenAI Codex | `.agents/skills/<skill-name>/SKILL.md` | Generated and committed by the package builder |
| Claude Code | `.claude/skills/<skill-name>/SKILL.md` | Generated and committed by the package builder |
| Manus | Import the generated `.skill` archive from the Skills tab, or import a public GitHub repository containing a root `SKILL.md` | Archive built by CI; import must be confirmed in a Manus workspace |
| Meta Muse consumer app | Upload `adapters/muse/MUSE-ACQUISITION-PLAYBOOK.md` as conversation context | Handoff only; no arbitrary permanent SKILL.md installer is currently documented |
| Other agents | Use the canonical `SKILL.md` files or create an adapter for the host's documented skill/import interface | Compatibility is not assumed; validate discovery and tool access |

## Source of truth and build

Edit only the canonical files under `skills/packs/acquisition-engine/`. Then run:

```bash
python scripts/build_skill_packages.py
python -m unittest discover -s tests -v
python -m unittest discover -s tests/runtime -v
```

The builder regenerates the Codex and Claude Code skill directories, creates `dist/acquisition-engine-native-skills.zip` for native import, `dist/acquisition-engine.skill` for Manus, and `dist/acquisition-engine-universal.zip` for other documented agent import mechanisms. Do not hand-edit generated copies. The CI workflow checks that native copies match their canonical source and uploads the native, Manus, and universal packages as workflow artifacts.

## Capability boundary

A discoverable skill supplies instructions and references; it does not grant browser, search, filesystem, messaging, CRM, or API access. Each host must expose the required tools. The agent must inspect actual tool availability and report blockers. Successful package validation is not an end-to-end acquisition test.


## Vendor-neutral package

The build now emits `dist/acquisition-engine-universal.zip`, containing the
canonical skills, schema, runtime controls, and universal integration
contract. Any host with a documented file/skill import path can use it after
capability validation. Hosts without Python execution or shared persistent
storage are limited to research/drafts and cannot claim full suppression or
lifecycle enforcement. Native skill discovery is generated for Codex and
Claude Code; Manus receives its archive; Meta Muse consumer app remains a
playbook handoff because no arbitrary SKILL.md installer is documented.
