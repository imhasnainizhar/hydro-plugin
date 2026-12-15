---
description: Scico mode in detail - the team, the cycle step by step, and the scico/ and rules/ folders where decisions are kept.
---

# Scico mode

Scico mode is the way of working this plugin gives Claude: a team of agents that agree on rules first, test independently, build, review, and only then call the work done. The [Introduction](../README.md) shows the short version. This page explains all of it.

## Start and stop

| You do | What happens |
|---|---|
| `/scico-mode <what you want>` | Starts the full cycle, beginning with a few questions about your rules |
| ask Claude for "Scico mode" | Same thing |
| `stop scico` | Turns the mode off. Your notes and folders stay |

The main chat then **becomes Captain**. You keep talking to it the way you always do.

## The team

Each agent has one job, and hooks stop them from doing each other's jobs.

| | Captain | scico-agent | Arbiter | Reviewers |
|---|---|---|---|---|
| Rules and notes | **writes** | reads | reads | reads |
| Production code | no | **writes** | no | reads |
| Tests | no | no | **writes** | reads |

* **Captain doesn't code.** A main agent that also writes code fills its memory with files and diffs, and its decisions get worse. Captain holds goals, rules and reports. The builders hold the code.
* **Arbiter is separate on purpose.** Captain wants the code to work. Arbiter wants proof that it does what the business needs. It sees the rules and the interface, never Captain's implementation plan, so its tests can't be shaped around the code.

## The cycle, step by step

### 1. Rules

Before any code, Captain runs a **pre-flight**: it walks a checklist (who can do what, the data, outside services and the accounts they need, the stack, the look, speed and security limits, how and when work is shipped) and puts every unanswered item on an open-questions list. Nothing is left on that list when you say go. After that, Captain does not interrupt you until the final result, except for a real emergency: a leaked secret, an action that would destroy data or spend money, or work that would leave the scope you approved. Everything else becomes a safe, logged decision that you review at the end.

Captain asks short rounds of questions and proposes defaults. Answer in your own words, or say "defaults are fine". Anything you say that constrains the work counts as a rule, including preferences ("use pnpm") and corrections ("trials are 14 days, not 30").

Captain turns your answers into numbered rules:

| Prefix | Means | Example |
|---|---|---|
| `BR-01` | **B**usiness **R**ule: what must be true | A coupon can be used once per customer |
| `BH-01` | **B**e**h**avior: what a user sees or can do | An expired coupon shows "This code has expired" |
| `NF-01` | **N**on-**f**unctional bar: speed, size, limits | Checkout responds in under 300 ms |

You accept the batch before anything moves on.

### 2. Tests

Arbiter first **challenges** the rules: gaps, contradictions, cases nobody thought of. Then it writes the tests, and they all fail, because there is no code yet. Each rule gets a happy test, a boundary test and a "must not happen" test. Captain writes the interface contract (the function names and errors), and a builder adds empty stubs so the tests can run.

### 3. Build

scico-agents write the code to make the failing tests pass, each following a fixed [ScicoBook](../reference/scicobook.md) job (a bug fix, a feature slice, a migration, a CI pipeline and so on). Big tooling and git jobs go to them too, so Captain's own context stays small. Each builder runs only the tests of its own rules. When the work splits into independent pieces (different files, no dependency between them), Captain runs them **in parallel** automatically, using a feature called `scico-swarm`.

### 4. Check

Captain checks the seal and reruns the affected tests, then one fresh Arbiter gives a verdict for the whole batch. Each rule gets a status:

| Status | Meaning |
|---|---|
| `GREEN` | its tests pass |
| `RED` | a test fails: back to step 3 |
| `MISSING` | no test yet |
| `DEFERRED` | you decided to postpone it |
| `DISPUTED` | a test-change request is open; see below |

If a rule is still `RED` after 3 build rounds, Captain investigates, parks it and carries on. It stays red, the gate stays red, and the final result tells you.

### 5. Review

First, a builder merges your branch's upstream into it (locally), reruns the full suite once and writes **one shared diff**. Then, all reading that diff:

1. `scico-reviewer` looks for bugs and security problems, and `gray-hunter` checks comments.
2. `scico-quality-reviewer` judges maintainability. Say "skip quality review" and it won't run.

Each reviewer writes its full report to `.scico/reports/` and hands back a short summary. A builder merges the reports into one findings table. Captain accepts or rejects each finding; rejecting a serious one (`critical`, `bug`, `blocker`) needs a reproduction and is flagged in the result. Nits are listed in the result and not fixed.

If a finding shows that something a rule *should* promise isn't tested, it is an **edge finding**. It is fixed only after a rule is added and Arbiter writes a failing test for it, so the bug can't quietly return.

### 6. Fix

Accepted findings are fixed by scico-agents. All fixes are batched, then the tests run again and Arbiter gives one new verdict (back to step 4).

A mistake that review caught is also made impossible to repeat. For each class of mistake (not each instance), Captain starts a scico-agent on the `guard` job. It adds the strongest check that fits, such as a type, a lint rule, a CI check or a hook, shows the check failing on the mistake, and fixes existing violations. If no machine can check it, the class is logged as review-only with the reason.

### 7. Final gate

One last full check: the test seal is intact, every rule has its tests, no blocking finding is open, and the whole suite passes. A feature is done when every rule is `GREEN` or `DEFERRED`.

{% hint style="success" %}
**Shipping is always yours.** Syncing upstream into your branch is local. Pushing, opening or merging a pull request happens only when you ask.
{% endhint %}

At any time, a **new or changed rule goes back to step 2**. Arbiter rewrites the tests, never Captain.

{% hint style="info" %}
**You talk at the start and get the result at the end.** Every question (features, rules, design, architecture, Arbiter's challenges) is settled before you say go. After that nobody interrupts you: ambiguities become `ASSUMED` rules, and everything Captain decided on its own is listed with ⚑ in the final result.
{% endhint %}

## Where decisions are kept

Long conversations are where rules get lost: when Claude compacts a chat into a summary, something said once forty messages ago is what gets dropped. So Scico writes everything down, in three places.

| Where | What it holds | Written by |
|---|---|---|
| `.scico/rules.md` (the **ledger**) | Every rule, preference and constraint you state, word for word, the moment you say it | Captain |
| `scico/` | The decided truth, in small files, one topic per file | Captain |
| `rules/` | How code is written in this project | Captain, with your yes |

```
you say it ──► ledger (your exact words) ──► scico/ file (precise and testable)
```

Briefs between agents only carry **pointers** to these files ("read `scico/business/members.md`"), never a retelling, so nothing is distorted along the way.

### The `scico/` folder

The project's decisions, committed to your repo so they outlive the chat.

Three layers, kept in three places. Business rules say what must be true, in plain domain words. Implementation says how the system does it. Decisions say why. Implementation and decisions point at rule IDs. A rule never points back at them, so changing a technology never touches a rule.

| Path | Holds |
|---|---|
| `index.md` | A map of the folder and what is currently open |
| `glossary.md` | One definition for every domain word ("customer", "trial") |
| `scope-and-constraints.md` | What is in and out, deadlines, tech stack |
| `open-questions.md` | Unknowns, and what is assumed meanwhile |
| `business/` | One file per area (`members.md`, `billing.md`), the `BR`, `BH` and `NF` rules, and `access.md` for who can do what |
| `implementation/` | `data-model.md`, `interface-contract.md`, `benchmarks.md`, architecture. Each file says which rules it serves |
| `decisions/` | One file per decision (`D-29-roles-per-workspace.md`) with its status, the rules it affects and the alternatives rejected |
| `trace.md` | Generated: every rule, the test or check that enforces it, and the rules that have none |

The index of `business/`, the index of `decisions/` and `trace.md` are written by `scripts/scico_docs.py`, never by hand. The same script checks the layers: it fails when a business rule contains a technical word such as "endpoint" or "JSON", when a rule points at design, or when a generated file is stale.

Each decision is written the moment it is made, and each file has a revision number that goes up on every edit, so any agent knows when to re-read it.

### The `rules/` folder

How code is written here: style, architecture, CI checks, testing, security. It is split into small files so each agent reads only what it needs (Arbiter reads `testing.md`, a builder reads `style.md`). Each rule is one line with what enforces it:

```
R-ci-01  `pnpm lint && pnpm test` must pass before any commit.   enforced by: CI
```

Scico only uses `rules/` when nothing else already covers it:

| Your project has | Scico does |
|---|---|
| a `CLAUDE.md` or `AGENTS.md` | follows it, never creates `rules/` |
| only `rules/index.md` | uses it |
| neither | suggests creating `rules/` **once**, and builds it from your lint and CI config only if you say yes |

## Why the tests can't be bent

"Tests pass" only means something if the builders can't touch the tests. Scico enforces that with hooks, not promises:

* Before each action, a hook blocks the builders from writing test files, updating snapshots, or sealing.
* After each action, a hook compares the test files with a trusted copy kept outside your project and **puts back** anything that changed.
* At each verdict and the final gate, the tests are checked against that seal.

A builder that thinks a test is wrong never asks you and never edits it. It files a **test-change request** with the rule, the reason and the evidence. Captain passes it to Arbiter, who checks it against the *rule text* and asks one question: could a build that breaks the rule still pass if the test changed as requested? If so it is a shortcut and is rejected. Otherwise Arbiter changes the test itself. "The code doesn't do that" is never a reason.

Every Arbiter is a fresh agent for one job; review, slop and sync fixes are batched so Arbiter gives one verdict for all of them. Reviewers only report, all reading one shared diff; Captain coordinates every fix through builders. While working only the tests of the rules in play run; the full suite runs once, at the final gate.

### Changing a test yourself

You can always edit a test. Then tell Scico to accept it, **in your own terminal** (Claude is blocked from running this):

```bash
npx @thehasnainizhar/scico-plugin seal
```

Type `SEAL` when asked. Without it, the watchdog puts your edit back on Claude's next action. The final gate lists every seal you made.

{% hint style="warning" %}
This protects against an agent under pressure to turn tests green, not against someone determined who is already running as you.
{% endhint %}

## Good to know

**Long sessions.** At a good stopping point Captain saves the cycle's progress. Run `/compact`, and hooks restore the mode, your whole ledger and the `scico/` index, so Captain carries on instead of restarting the questions.

**Skipping steps.** Pure styling, docs or config changes can skip steps 1 and 2. That is Captain's call, and it is flagged. Anything that changes what a user sees or can do, or a speed bar, is never skipped.

**UI and design.** For screens and visuals, Scico has design skills that ask about your goal and taste, show a few options, then build. See the project [README](https://github.com/imhasnainizhar/scico-plugin#readme).

**Tokens.** Every agent is fresh and short-lived, and starts at high effort: on sonnet 5.5, except explorer, which starts on haiku 5.5. Captain promotes one only for risky, stuck or thin-result work, never past opus 5.5 at medium, and runs mechanical ScicoBook jobs (merging reviews, drafting the result, writing stubs) on haiku 5.5. After a compaction only the active ledger rows are restored. Skill descriptions are short, and long detail sits in `references/` files that load only when needed. While working only the affected tests run, and the full suite runs once at the gate. Reviewers share one diff, and a large diff is split between them. A spawn budget stops loops that do not converge. To compact the context at about 300k tokens, run `npx @thehasnainizhar/scico-plugin compact`.

**Notifications.** If you use Remote Control you hear about: the final result (including any stuck rule), and escalating CI or deploy failures. Never routine progress.

## What next

Working on something where a mistake is expensive, like billing or login? Add [Consensus mode](consensus.md).
