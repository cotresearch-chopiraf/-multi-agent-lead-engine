# Data Model

## Core entities
- **Workspace**: one business identity and its data boundary.
- **Campaign**: one target segment, offer, source plan, and approval policy inside a workspace.
- **Lead**: one company candidate with provenance and lifecycle status.
- **Activity**: immutable event such as discovered, researched, reviewed, draft approved, sent, reply received, or opt-out.
- **Suppression**: a contact or company that must not be contacted, with scope and timestamp.
- **Opportunity**: a human-confirmed sales opportunity and its stage/value.

## Data quality
Use null/unknown rather than guessing. Store normalized values alongside raw source values where useful. Preserve timestamps and source URLs. Do not store sensitive personal data. Keep contact-level access scoped to the workspace.

## Metrics
Discovered != qualified != contacted != replied != opportunity != customer. Always report each stage separately.
