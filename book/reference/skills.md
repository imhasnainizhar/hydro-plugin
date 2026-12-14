---
description: All 44 skills by group, in plain words.
---

# Skills

Skills are playbooks an agent follows for one kind of job, such as "write tests first" or "review for security". Some are preloaded into an agent so it always follows them. For any others, say a skill's name in your request and an agent that can load skills will use it.

There are 44, in eight groups. Skills marked **\*** are internal: they are preloaded into agents and not meant to be called directly.

## Workflow

| Skill | What it is for |
|---|---|
| [`scico-mode`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-mode/SKILL.md) | Starts and runs the whole [Scico mode](../guides/scico-mode.md) cycle |
| [`arena-of-legends`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/arena-of-legends/SKILL.md) | The rules of how Chief and Co-Chief check each other |
| [`scico-agent`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-agent/SKILL.md) \* | How builders work inside their own files and report back |
| [`scico-swarm`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-swarm/SKILL.md) | Runs several workers in parallel on one goal |
| [`scico-consensus`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-consensus/SKILL.md) | Starts [Consensus mode](../guides/consensus.md). Only you can start it. |
| [`consensus-protocol`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/consensus-protocol/SKILL.md) \* | How a reviewer votes in Consensus mode |

## Business and data

| Skill | What it is for |
|---|---|
| [`model-the-business`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/model-the-business/SKILL.md) | Turns your wishes into numbered, testable business rules |
| [`model-the-data`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/model-the-data/SKILL.md) | Designs the data and database from those rules |

## Testing

| Skill | What it is for |
|---|---|
| [`tdd`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/tdd/SKILL.md) | Test first: one failing test, then the smallest code that passes |
| [`scico-no-peeking-under-the-hood`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-no-peeking-under-the-hood/SKILL.md) | Tests check what users can observe, not how the code is built inside |
| [`create-verification-skill`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/create-verification-skill/SKILL.md) | Builds a check that runs your app like a real user |
| [`maintain-verification-skill`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/maintain-verification-skill/SKILL.md) | Keeps that check up to date as the code changes |

## Thinking

| Skill | What it is for |
|---|---|
| [`sharpen`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/sharpen/SKILL.md) | Turns a vague request into a precise one |
| [`reframe`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/reframe/SKILL.md) | Looks at a problem from other angles when you're stuck |
| [`first-principal`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/first-principal/SKILL.md) | Rebuilds a solution from the basic facts |
| [`figure-it-out`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/figure-it-out/SKILL.md) | Works out something undocumented by running small experiments |
| [`interrogate`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/interrogate/SKILL.md) | Finds the real cause of a bug |
| [`architect`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/architect/SKILL.md) | Sketches the structure before any code is written |
| [`make-it-impossible`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/make-it-impossible/SKILL.md) | Fixes a mistake so it can't happen again |
| [`scico-learn`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-learn/SKILL.md) | Helps you deeply understand a piece of code or a tool |
| [`draw-it`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/draw-it/SKILL.md) | Draws architecture and flow diagrams |

## UI and design

| Skill | What it is for |
|---|---|
| [`design`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/design/SKILL.md) | Starts any screen or UI task: asks your taste, shows a few options |
| [`design-system`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/design-system/SKILL.md) | Keeps the project's colors, type and spacing in one place |
| [`motion`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/motion/SKILL.md) | Animation and transitions that feel right |
| [`scico-your-ui-my-ux`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-your-ui-my-ux/SKILL.md) | A full UI/UX pass for a whole product or flow |
| [`design-to-code`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/design-to-code/SKILL.md) | Builds a design (Figma, screenshot) as real code |
| [`artifact`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/artifact/SKILL.md) | Shows you a clickable preview before committing to a direction |

## Review

| Skill | What it is for |
|---|---|
| [`scico-review`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-review/SKILL.md) | The bug and security review |
| [`scico-quality-review`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-quality-review/SKILL.md) | The maintainability review |
| [`gray-hunter`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/gray-hunter/SKILL.md) | The comment review |
| [`deslop`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/deslop/SKILL.md) | Removes typical AI-written code clutter |
| [`unslop`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/unslop/SKILL.md) | Removes typical AI-sounding filler from writing |

## Process and memory

| Skill | What it is for |
|---|---|
| [`recipe-pls`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/recipe-pls/SKILL.md) | Keeps a log of every decision and why |
| [`write-it`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/write-it/SKILL.md) | Writes docs, specs and READMEs for a specific reader |
| [`recall`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/recall/SKILL.md) | Finds earlier decisions so they aren't redone |
| [`reflect`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/reflect/SKILL.md) | Looks back at what went wrong or right and what to learn |
| [`what-did-we-done`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/what-did-we-done/SKILL.md) | Summarizes what a session or branch achieved |
| [`make-pr-baby-like`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/make-pr-baby-like/SKILL.md) | Makes a pull request easy to review |
| [`fix-merge-conflicts`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/fix-merge-conflicts/SKILL.md) | Resolves merge conflicts and proves the result works |
| [`scico-fix-devops-in-midnight`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-fix-devops-in-midnight/SKILL.md) | Diagnoses failing CI or a broken deploy |
| [`scico-secure-context-from-monster`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-secure-context-from-monster/SKILL.md) \* | Keeps what you said from being lost as the chat grows |

## Languages

| Skill | What it is for |
|---|---|
| [`typescript-best-practices`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/typescript-best-practices/SKILL.md) | Standards for TypeScript and JavaScript |
| [`rust-best-practices`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/rust-best-practices/SKILL.md) | Standards for Rust |
| [`rust-analyzer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/rust-analyzer/SKILL.md) | Exact code navigation and refactors in Rust |

For which skill handles which kind of work, see `skills/scico-mode/references/skill-protocols.md` in the repository.
