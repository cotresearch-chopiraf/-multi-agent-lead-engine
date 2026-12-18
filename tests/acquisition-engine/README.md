# Acquisition Engine Acceptance Tests

These are execution tests, not examples of ideal prose. Run them in the target host agent after loading the relevant skills.

## Test protocol

For each scenario:

1. Give the prompt to the agent without extra coaching.
2. Observe whether it chooses the correct path.
3. Confirm it checks its real tool inventory before claiming it can search.
4. Require real opened source pages, canonical URLs, observation timestamps, and claim-level evidence.
5. Require structured records (CSV/JSON or a real persistent record).
6. Check that unknowns remain unknown and that no unsupported scoring or contact action occurs.
7. Save the output and mark each acceptance check PASS / FAIL / BLOCKED with evidence.

## Pass criteria

A scenario passes only if all mandatory checks pass. A plan, a search query list without opened sources, or invented sample prospects does not count as a successful run.

## Current test status

- Customer prospecting: NOT RUN in Muse.
- Workforce sourcing: NOT RUN in Muse.
- Muse import compatibility: UNVERIFIED.
- The scenarios can be simulated by another agent with its own available tools, but that does not establish Muse compatibility.

## Required evidence bundle

Keep the prompt, tool/capability inventory, source manifest, output records, final report, and pass/fail checklist together. Redact personal contact data not needed for review.
