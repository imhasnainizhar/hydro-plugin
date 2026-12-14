---
description: All eight agents, their roles and preloaded skills.
---

# Agents

| Agent | Role | Preloaded skills |
|---|---|---|
| `chief` | Main chat under `/scico-mode`. Orchestrates, decides, keeps `scico/` and `rules/`, delegates all code. Never a subagent | none (drives `scico-mode`, `arena-of-legends`, `model-the-business`, `model-the-data`, `architect`, `scico-swarm`, `recipe-pls`) |
| `co-chief` | Standing agent. Briefing in, tests and benches out, plus verdicts. Modes: PROVISION, CHALLENGE, BENCHMARK, VERDICT, DISPUTE | `scico-agent`, `arena-of-legends`, `scico-no-peeking-under-the-hood`, `tdd`, `interrogate` |
| `scico-agent` | The builder: slices, stubs, scripts, fixes, branch syncs | `scico-agent`, `tdd`, `scico-no-peeking-under-the-hood`, `scico-secure-context-from-monster` |
| `scico-reviewer` | Bugs, security, broken rules. Read-only | `scico-review`, `scico-secure-context-from-monster` |
| `scico-quality-reviewer` | Maintainability. Read-only, optional | `scico-quality-review`, TypeScript and Rust best practices |
| `gray-hunter` | Comment verdicts: KILL, ENCODE, RESHAPE, HOLD, SPARE. Read-only | `gray-hunter` |
| `explorer` | Read-only search of code and web. Haiku | none |
| `consensus-reviewer` | Independent voter under `/scico-consensus`. Read-only, blind | `consensus-protocol`, `scico-review`, `scico-quality-review` |

Agents with a `tools:` allowlist (Co-Chief, reviewers, explorer) cannot load extra skills; they only have what is preloaded. `scico-agent` inherits all tools, so you can ask Chief to name another skill in its brief.

`scico-agent` and `consensus-protocol` are internal skills (`user-invocable: false`): preloaded into their agents, not meant to be called directly.
