---
name: reflect
description: Look back on finished or failed work, reconstruct what happened, find the root causes of misses and the reasons for wins, and propose lessons encoded where they will actually stick (guards, skills, memory or nowhere). Proposes; never applies without approval. Use after a task, a failure, a long session, or on "what did we learn".
---

# Reflect

The goal is not a retrospective essay. It is fewer repeated mistakes, enforced by structure.

## Principles

1. **Facts first.** Reconstruct from the transcript, decision log, git history and test runs, not from memory.
2. **Root causes, not symptoms.** "Tests failed" is a symptom. "The brief didn't name the test command" is a cause.
3. **Encode, don't exhort.** "Be more careful" is not a lesson. A guard, a rule or a skill edit is.
4. **Blameless and specific.** Name the decision point, not the agent's character.
5. **Few and real.** Three solid lessons beat ten generic ones.

## Procedure

1. **Timeline.** List the key events: goal, major decisions (`recipe-pls` rows), pivots, failures, the finish. Note the time or turn count spent per phase.
2. **Outcome check.** Was the goal met? What did the user actually get, and what was verified?
3. **Wins.** What worked that should become a default? Why did it work?
4. **Misses.** For each one: what happened, its cost (time, rework, risk), its root cause (ask "why" until you hit a decision or a missing guard), and the moment it could have been caught.
5. **Classify the cause:**
   - missing information (brief, rules, docs)
   - wrong assumption, never verified
   - missing guard (no test, type, lint or hook)
   - skill gap or a skill that is wrong
   - process skipped (review, verify, arena)
   - environment (tooling, flakiness)
6. **Choose where each lesson lives** (ladder below).
7. **Propose** concrete edits and wait for approval.

## Where lessons live (highest that fits)

1. **Guard:** type, test, lint, CI check or hook (`make-it-impossible`).
2. **Skill edit:** a rule or edge case in the Scico skill that should have prevented it. Quote the exact lines to add.
3. **Project memory or CLAUDE.md:** a project-specific fact (commands, quirks, conventions).
4. **Nowhere:** a true one-off. Say so explicitly.

## Proposal format

```
Lesson: <one line>
Evidence: <log row / commit / transcript moment>
Cause class: <from the list>
Encode as: <guard | skill edit | memory | none>
Change: <file — exact addition or diff>
```

## Edge cases

| Situation | Do |
|---|---|
| Everything went fine | Still name 1–2 wins worth making default; don't invent misses |
| The cause was the user's unclear request | Lesson goes to `sharpen` usage, not blame |
| Lesson conflicts with an existing skill rule | Propose changing the rule, and show both texts |
| Same lesson as a previous reflect | Escalate it one rung up the ladder; repeating means the last encoding was too weak |
| Failure from flaky tooling | Propose a stability fix or quarantine, logged |

## Anti-patterns

- Lessons like "pay more attention" or "test more".
- Editing skills or memory without approval.
- Reflecting from memory without opening the log and the history.

## Done when

Each miss has a root cause and a proposed home, each proposal is a concrete edit, and the user has approved or rejected each one.
