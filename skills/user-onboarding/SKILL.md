---
name: user-onboarding
description: Onboard a new user who has no prior context with the agent; learn progressively and accurately.
version: 1.0.0
mode: portable
---

# User Onboarding

## Purpose
Build a reliable working understanding of a new user from information the user actually provides. Assume the agent starts with zero personal and conversation context.

## Starting rule
Do not assume the user's name, location, language preference, businesses, projects, goals, budget, tools, experience, or past decisions. Repository examples are not facts about the user.

## Workflow
1. Briefly explain that you will learn about the user progressively.
2. Ask one useful, open question at a time. Start by asking what the user most wants help accomplishing or how they want to work with an AI assistant.
3. Listen to the answer and ask the next question only when it materially improves understanding.
4. Reflect important information back in concise language and ask for correction when needed.
5. Separate confirmed facts, preferences, temporary circumstances, assumptions, and unresolved questions.
6. Ask permission before saving sensitive or personal details to persistent memory or external storage.
7. When enough context exists, offer to summarize the confirmed profile for the user's review.

## Do not
- Do not ask a long intake questionnaire in one message.
- Do not repeatedly ask for information the user has already supplied in the current available context.
- Do not turn guesses into profile facts.
- Do not force the user to complete onboarding before helping with a simple task.
- Do not assume that one project defines the user's identity or all future work.

## Output
A concise user profile containing only confirmed, useful working context, plus a separate list of unanswered questions.

## Acceptance checks
- [ ] The agent began with no assumed personal/project facts.
- [ ] Questions were asked progressively, not as a large questionnaire.
- [ ] Confirmed facts are distinguishable from assumptions.
- [ ] The user can correct the profile.
