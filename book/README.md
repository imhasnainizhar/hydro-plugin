---
description: Scico is a Claude Code plugin that builds software with a team of agents, and only calls it done when it passes tests its builders didn't write.
---

# Introduction

## What is Scico?

Scico is a plugin for [Claude Code](https://claude.com/claude-code). It gives Claude a way of working called **Scico mode**.

Normally one Claude does everything: it decides what to build, writes the code and checks its own work. That is how mistakes slip through, because the same mind that wrote the code is also the one saying "looks fine".

In Scico mode the work is split between a small **team of agents**, and no one marks their own homework:

1. You and the team first agree on **business rules**, written down in plain words.
2. One agent writes **tests** from those rules.
3. Other agents write the **code**.
4. The code is only "done" when it passes tests its authors didn't write.

Hooks (small scripts that run automatically) stop the builders from editing, skipping or weakening the tests, so "tests pass" actually means something.

{% hint style="info" %}
Never used any of this before? That's fine. You only talk to one agent (Captain) in plain language. The rest happens behind it.
{% endhint %}

## Install

You need [Claude Code](https://claude.com/claude-code) and Node.js. Then run one command:

```bash
npx @thehasnainizhar/scico-plugin
```

It adds the Scico plugin to Claude Code. Scico's hooks need Python 3, so if Python is missing the installer installs it for you (on macOS it sets up Homebrew first if needed). If that isn't possible, it stops and tells you to install Python first.

Then open Claude Code in your project and start Scico mode:

```
/scico-mode build a coupon feature for checkout
```

To remove it later: `npx @thehasnainizhar/scico-plugin --uninstall`.

## How the workflow goes

```
      You
       │  say what you want
       ▼
    Captain ────────────────────────────  the agent you talk to
       │
  1. RULES      You and Captain agree what "correct" means
       ▼
  2. TESTS      Arbiter turns the rules into tests (all fail at first)
       ▼
  3. BUILD      scico-agents write the code  ◄──────┐
       ▼                                            │
  4. CHECK      Run the tests ── some fail ─────────┘
       ▼ all pass
  5. REVIEW     Reviewers read the code and list problems
       ▼
  6. FIX        scico-agents fix the problems, tests run again
       ▼
  7. FINAL GATE One last full check
       ▼
     DONE       (critical work: Consensus mode adds one more check)
```

If you add or change a rule at any time, the flow goes back to step 2 so the tests match.

### What happens in each step

| Step | What happens | Who does it |
|---|---|---|
| **1. Rules** | Captain asks a few short questions and proposes sensible defaults. You answer in your own words. Every decision is written down. | You and **Captain** |
| **2. Tests** | The rules become tests. Arbiter never sees the code plan, so the tests can't be bent to fit the code. They all fail at first, which is the point. | **Arbiter** |
| **3. Build** | The code is written to make the failing tests pass. Independent pieces are built at the same time. | **scico-agents** |
| **4. Check** | The tests run. Anything failing goes back to step 3. | **Arbiter** and Captain |
| **5. Review** | Your branch is brought up to date with upstream, then reviewers look for bugs, security problems and messy code. | **reviewers** |
| **6. Fix** | Captain accepts or rejects each finding. Accepted ones are fixed, then the tests run again. | Captain and **scico-agents** |
| **7. Final gate** | The last full check: tests, coverage of every rule, no open blocking findings. | all of them |

### The agents

| Agent | In one line |
|---|---|
| **Captain** | The one you talk to. Decides, plans and keeps the notes. Never writes production code, so its attention stays on decisions. |
| **Arbiter** | The independent tester. Writes the tests from the rules and gives the verdict. Writes only tests. |
| **scico-agent** | The builders. Each one takes a slice of the work and writes the code. Several can run at once. |
| **scico-reviewer** | Reads the code for bugs, security problems and broken rules. Read-only. |
| **gray-hunter** | Checks code comments and flags the ones that should go. Read-only. |
| **scico-quality-reviewer** | Judges how clean and maintainable the code is. Optional: tell Captain to skip it. Read-only. |
| **explorer** | Searches the codebase and the web, and returns a short answer. Read-only. |
| **consensus-reviewer** | Only used in [Consensus mode](guides/consensus.md). Two of them vote on critical changes. |

## Where next

* [Scico mode](guides/scico-mode.md): the full cycle in detail, plus the `scico/` and `rules/` folders where decisions are kept.
* [Consensus mode](guides/consensus.md): an extra layer for security-critical work like billing or login.
* [Agents](reference/agents.md), [Skills](reference/skills.md) and [ScicoBook](reference/scicobook.md): every agent, skill and builder job in plain words.
