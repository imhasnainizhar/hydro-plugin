---
name: reflect
description: Look back on finished or failed work, find root causes and propose lessons encoded where they stick. Never applies without approval.
---

# Reflect

The goal is fewer repeated mistakes, enforced by structure, not an essay. Reconstruct from the transcript, the decision log, git history and test runs, never from memory. Three solid lessons beat ten generic ones.

## 1. Rebuild the run

Timeline: goal, major decisions (`recipe-pls` rows), pivots, failures, the finish, time per phase. Did the user get the goal, and what was verified?

## 2. Wins and misses

Wins worth making a default, and why they worked. For every miss, one card:

```
Miss: <what happened>   Cost: <time, rework, risk>
Why (ask until you hit a decision or a missing guard): <root cause>
Caught earlier at: <the moment>      Cause class: <below>
```

| Cause class | Example |
|---|---|
| missing information | the brief did not name the test command |
| unverified assumption | assumed the field was nullable |
| missing guard | no test, type, lint or hook |
| skill gap or wrong skill | a rule in a skill misled the agent |
| process skipped | review, verify or the arena |
| environment | flaky tooling |

"Tests failed" is a symptom, not a cause. Blameless and specific: name the decision point, not anyone's character.

## 3. Choose where the lesson lives (highest that fits)

| Home | When |
|---|---|
| Guard: type, test, lint, CI, hook | the mistake can be made mechanically impossible (`make-it-impossible`) |
| Skill edit | a rule or case that should have prevented it; quote the exact lines |
| `CLAUDE.md` or project memory | a project fact: commands, quirks, conventions |
| Nowhere | a true one-off; say so |

## 4. Propose, then wait

```
Lesson: <one line>   Evidence: <log row, commit or transcript moment>
Cause class: <…>     Encode as: <guard | skill edit | memory | none>
Change: <file: exact addition or diff>
```

Edit nothing until the user approves each proposal. "Be more careful" is not a lesson. The same lesson twice means the last encoding was too weak: move it one rung up. If everything went fine, name one or two wins and invent no misses. A failure caused by an unclear request is a `sharpen` lesson, not blame.
