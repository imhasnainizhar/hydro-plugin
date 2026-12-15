---
description: The eight agents in Scico, Captain included, and what each one does.
---

# Agents

Agents are the team members. There are eight, Captain included. Each has one job. The instructions they follow are [skills](skills.md).

| Agent | What it does | Writes files? |
|---|---|---|
| **Captain** | Your main chat under Scico mode. Plans, writes the business rules into `scico/`, orchestrates, and delegates all code. Its role lives in the [scico-mode](https://github.com/imhasnainizhar/scico-plugin/blob/main/skills/scico-mode/SKILL.md) skill. | No |
| [`arbiter`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/arbiter.md) | The independent tester. Checks the rules, writes the tests from them, and judges test-change requests. Its rules are all in its agent file. A fresh Arbiter is spawned for every job. | Tests only |
| [`scico-agent`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-agent.md) | The task executor. Captain leads; a scico-agent runs one task: a slice of the code, a test run, a stub, a script, a fix, a pipeline or an artifact, by a [ScicoBook](scicobook.md) job. Many can run at once. Never prompts you: questions and test-change requests go to Captain. | Production code |
| [`scico-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-reviewer.md) | Reads a change for bugs, security problems and broken rules. | No |
| [`scico-quality-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-quality-reviewer.md) | Judges how clean and maintainable the code is. Optional. | No |
| [`gray-hunter`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/gray-hunter.md) | Reads code comments and decides which should go: `KILL`, `ENCODE`, `RESHAPE`, `HOLD` or `SPARE`. | No |
| [`explorer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/explorer.md) | Searches the codebase and the web, then returns a short answer instead of a pile of files. | No |
| [`consensus-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/consensus-reviewer.md) | One of two independent voters in [Consensus mode](../guides/consensus.md). Votes blind. | No |

{% hint style="info" %}
Captain is your main chat in Scico mode and is counted here as the eighth agent. It is not a spawned helper: it leads, and runs no code or tests itself. Every agent starts at high effort, on sonnet 5.5 except explorer (haiku 5.5); Captain may promote one spawn, at most to opus 5.5 at medium. Agents with a fixed tool list (Arbiter, the reviewers, explorer) only use the skills preloaded into them. `scico-agent` can use more, so you can ask Captain to name another skill in a scico-agent's brief.
{% endhint %}
