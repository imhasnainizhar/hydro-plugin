---
description: The eight agents in Scico and what each one does.
---

# Agents

Agents are the team members. Each has one job. The playbooks they follow are [skills](skills.md).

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
