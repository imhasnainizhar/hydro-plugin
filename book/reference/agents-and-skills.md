---
description: Every agent and skill in Scico, in plain words.
---

# Agents and skills

**Agents** are the team members. **Skills** are playbooks an agent follows for one kind of job (for example "write tests first" or "review for security"). Some skills are preloaded into an agent so it always follows them. For any others, say a skill's name in your request and an agent that can load skills will use it.

## Agents

| Agent | What it does | Writes files? |
|---|---|---|
| `chief` | The main chat in Scico mode. Decides, asks you about the rules, keeps the `scico/` and `rules/` notes, hands all code to builders and runs the cycle. | Notes only |
| `co-chief` | The independent tester. Takes Chief's briefing, challenges the rules, writes the tests, and gives the verdicts. Stays on standby between jobs. | Tests only |
| `scico-agent` | The builder. Writes a slice of the code, a stub, a script or a fix. Many can run at once. | Production code |
| `scico-reviewer` | Reads a change for bugs, security problems and broken rules. | No |
| `scico-quality-reviewer` | Judges how clean and maintainable the code is. Optional. | No |
| `gray-hunter` | Reads code comments and decides which should go: `KILL`, `ENCODE`, `RESHAPE`, `HOLD` or `SPARE`. | No |
| `explorer` | Searches the codebase and the web, then returns a short answer instead of a pile of files. | No |
| `consensus-reviewer` | One of two independent voters in [Consensus mode](../guides/consensus.md). Votes blind. | No |

{% hint style="info" %}
Chief is always your main chat, never a helper agent. Agents with a fixed tool list (Co-Chief, the reviewers, explorer) only use the skills preloaded into them. `scico-agent` can use more, so you can ask Chief to name another skill in a builder's brief.
{% endhint %}

## Skills

There are 44, in eight groups. Skills marked **\*** are internal: they are preloaded into agents and not meant to be called directly.

### Workflow

| Skill | What it is for |
|---|---|
| `scico-mode` | Starts and runs the whole [Scico mode](../guides/scico-mode.md) cycle |
| `arena-of-legends` | The rules of how Chief and Co-Chief check each other |
| `scico-agent` \* | How builders work inside their own files and report back |
| `scico-swarm` | Runs several workers in parallel on one goal |
| `scico-consensus` | Starts [Consensus mode](../guides/consensus.md). Only you can start it. |
| `consensus-protocol` \* | How a reviewer votes in Consensus mode |

### Business and data

| Skill | What it is for |
|---|---|
| `model-the-business` | Turns your wishes into numbered, testable business rules |
| `model-the-data` | Designs the data and database from those rules |

### Testing

| Skill | What it is for |
|---|---|
| `tdd` | Test first: one failing test, then the smallest code that passes |
| `scico-no-peeking-under-the-hood` | Tests check what users can observe, not how the code is built inside |
| `create-verification-skill` | Builds a check that runs your app like a real user |
| `maintain-verification-skill` | Keeps that check up to date as the code changes |

### Thinking

| Skill | What it is for |
|---|---|
| `sharpen` | Turns a vague request into a precise one |
| `reframe` | Looks at a problem from other angles when you're stuck |
| `first-principal` | Rebuilds a solution from the basic facts |
| `figure-it-out` | Works out something undocumented by running small experiments |
| `interrogate` | Finds the real cause of a bug |
| `architect` | Sketches the structure before any code is written |
| `make-it-impossible` | Fixes a mistake so it can't happen again |
| `scico-learn` | Helps you deeply understand a piece of code or a tool |
| `draw-it` | Draws architecture and flow diagrams |

### UI and design

| Skill | What it is for |
|---|---|
| `design` | Starts any screen or UI task: asks your taste, shows a few options |
| `design-system` | Keeps the project's colors, type and spacing in one place |
| `motion` | Animation and transitions that feel right |
| `scico-your-ui-my-ux` | A full UI/UX pass for a whole product or flow |
| `design-to-code` | Builds a design (Figma, screenshot) as real code |
| `artifact` | Shows you a clickable preview before committing to a direction |

### Review

| Skill | What it is for |
|---|---|
| `scico-review` | The bug and security review |
| `scico-quality-review` | The maintainability review |
| `gray-hunter` | The comment review |
| `deslop` | Removes typical AI-written code clutter |
| `unslop` | Removes typical AI-sounding filler from writing |

### Process and memory

| Skill | What it is for |
|---|---|
| `recipe-pls` | Keeps a log of every decision and why |
| `write-it` | Writes docs, specs and READMEs for a specific reader |
| `recall` | Finds earlier decisions so they aren't redone |
| `reflect` | Looks back at what went wrong or right and what to learn |
| `what-did-we-done` | Summarizes what a session or branch achieved |
| `make-pr-baby-like` | Makes a pull request easy to review |
| `fix-merge-conflicts` | Resolves merge conflicts and proves the result works |
| `scico-fix-devops-in-midnight` | Diagnoses failing CI or a broken deploy |
| `scico-secure-context-from-monster` \* | Keeps what you said from being lost as the chat grows |

### Languages

| Skill | What it is for |
|---|---|
| `typescript-best-practices` | Standards for TypeScript and JavaScript |
| `rust-best-practices` | Standards for Rust |
| `rust-analyzer` | Exact code navigation and refactors in Rust |

For which skill handles which kind of work, see `skills/scico-mode/references/skill-protocols.md` in the repository.
