---
description: The eight agents in Scico and what each one does.
---

# Agents

Agents are the team members. Each has one job. The playbooks they follow are [skills](skills.md).

| Agent | What it does | Writes files? |
|---|---|---|
| [`chief`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/chief.md) | The main chat in Scico mode. Decides, asks you about the rules, keeps the `scico/` and `rules/` notes, hands all code to builders and runs the cycle. | Notes only |
| [`co-chief`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/co-chief.md) | The independent tester. Takes Chief's briefing, challenges the rules, writes the tests, and gives the verdicts, and judges test-change requests. Stays on standby for the whole session. | Tests only |
| [`scico-agent`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-agent.md) | The builder. Writes a slice of the code, a stub, a script or a fix. Many can run at once. Never prompts you: questions and test-change requests go to Chief. | Production code |
| [`scico-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-reviewer.md) | Reads a change for bugs, security problems and broken rules. | No |
| [`scico-quality-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/scico-quality-reviewer.md) | Judges how clean and maintainable the code is. Optional. | No |
| [`gray-hunter`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/gray-hunter.md) | Reads code comments and decides which should go: `KILL`, `ENCODE`, `RESHAPE`, `HOLD` or `SPARE`. | No |
| [`explorer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/explorer.md) | Searches the codebase and the web, then returns a short answer instead of a pile of files. | No |
| [`consensus-reviewer`](https://github.com/imhasnainizhar/scico-plugin/blob/main/agents/consensus-reviewer.md) | One of two independent voters in [Consensus mode](../guides/consensus.md). Votes blind. | No |

{% hint style="info" %}
Chief is always your main chat, never a helper agent. Agents with a fixed tool list (Co-Chief, the reviewers, explorer) only use the skills preloaded into them. `scico-agent` can use more, so you can ask Chief to name another skill in a builder's brief.
{% endhint %}
