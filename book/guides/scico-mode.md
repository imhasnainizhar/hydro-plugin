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

* **Captain leads, it doesn't execute.** A main agent that also writes code or runs tests fills its memory with files, diffs and test output, and its decisions get worse. Captain holds goals, rules and reports. scico-agents, the task executors, write the code and run the tests.
* **Captain leads and never executes, and a hook makes it so.** It runs no command, not even a `git log`: it gives the whole subtask behind that command to one scico-agent and takes a short report. It reads no code and searches nothing itself; it asks `explorer`. It reads and writes only its notes (`.scico/`, `scico/`, `rules/`). Every turn re-reads everything in Captain's context, so each line of output kept out of it is saved on every turn after.
* **One shot, cheap models.** Once the job is clear, Captain spawns every independent agent in one turn, and hands over bundles of work (all the checks, the git reads and the commit are one scico-agent), never one agent per small call. Work is cut into small slices (about 10 turns each), never one giant task; a long opus job is split so only its complex core stays on opus, and an agent that finds its task too big stops and reports `SPLIT:`. Agents run on sonnet; `explorer` on haiku. Opus is only for really complex work (concurrency, auth, money, crypto, unsafe code, live-data migrations) and the brief must say `COMPLEX: <why>`. Captain runs on the model **you** pick; Scico never changes it.
* **Bug-targeted tests, cached.** A test exists only if it names the bug it catches (`gate` fails a tag that doesn't); there is no quota and no cap, and a bug found later gets one failing regression test before its fix. The full suite uses the runner's cache and only the tests that depend on what changed; a `test_command` with `--force`, `--no-cache` or `--runInBand` fails `gate`.
* **Arbiter is separate on purpose.** Captain wants the code to work. Arbiter wants proof that it does what the business needs. It sees the rules and the interface, never Captain's implementation plan, so its tests can't be shaped around the code.

## The cycle, step by step

### 1. Talk

Captain asks short rounds of questions, each with a recommended answer, until nothing is unclear (see [Before the first line of code](before-the-first-line.md)). Together you decide the **task list** for the session. When the work is new, Captain works out the business rules and the data model with you. If you want UI or design work, a scico-agent drafts it with the design skills, starting from your existing design system or the app's current look. Captain may offer a clickable artifact so you can compare options. Your pick is saved in `scico/design-system/`.

Anything you say that constrains the work counts as a rule, including preferences ("use pnpm") and corrections ("trials are 14 days, not 30"). Captain turns your answers into numbered rules:

| Prefix | Means | Example |
|---|---|---|
| `BR-01` | **B**usiness **R**ule: what must be true | A coupon can be used once per customer |
| `BH-01` | **B**e**h**avior: what a user sees or can do | An expired coupon shows "This code has expired" |
| `NF-01` | **N**on-**f**unctional bar: speed, size, limits | Checkout responds in under 300 ms |

Captain reads back what will be built, what will not, and what is assumed. You say go.

### 2. Tests

A scico-agent adds empty stubs from the interface contract (the function names and errors Captain wrote down). Then Arbiter checks the rules for gaps and contradictions; if it finds one, Captain asks you. Then Arbiter writes the tests, and they all fail, because there is no code yet. Each rule gets a happy test, a boundary test and a "must not happen" test. After this, nobody interrupts you except for an emergency.

### 3. Build

scico-agents write the code to make the failing tests pass, each following a fixed [ScicoBook](../reference/scicobook.md) job. Captain decides the order: pieces that depend on another wait for it, and independent pieces (different files, no dependency) run in parallel. Each scico-agent runs only the tests of its own rules, and a separate scico-agent confirms the result. When the work splits into independent pieces (different files, no dependency), Captain runs them **in parallel** automatically.

If a scico-agent thinks a test is wrong, it sends Captain a **test-change request** with a reason (Captain can send one too). Arbiter judges it and changes the test only if the reason is valid.

### 4. Full suite

A scico-agent runs every test, plus checks that the tests were not tampered with and that every rule has its tests. Anything red goes back to step 3. A piece of work that still fails after one retry is parked and reported to you at the end.

### 5. Review

`scico-reviewer` looks for bugs and security problems; `scico-quality-reviewer` judges maintainability (say "skip quality review" to skip it). Both read one shared diff. If UI was built, Captain also spawns a fresh scico-agent (never the one that built it) to check the screens against the chosen design: a match score per screen, and whether every animation matches the motion spec. A scico-agent merges their reports into one findings table. Captain accepts or rejects each finding; rejecting a serious one needs a reproduction and is flagged in the result. Nits are listed, not fixed.

Accepted findings are fixed in one batch. Then only the changed part is reviewed again, and the full suite runs again (back to step 4). When review catches a mistake an agent made, Captain can start one scico-agent to make that mistake impossible to repeat, with a type, lint rule, CI check or hook.

### 6. Comments

`gray-hunter` reads the code comments and decides which should go. It runs in step 5 in the same turn as the reviewers, and the one-shot fix applies its verdicts together with the accepted review findings. Nothing spawns in this step.

### 7. Consensus

Only in [Consensus mode](consensus.md): two blind reviewers must both approve the committed change.

### 8. Ship

When everything is green, Captain splits the work by feature. A scico-agent per feature commits it, opens a pull request, and then **stays on that PR** to fix CI failures, answer review comments and resolve conflicts, until it is healthy. Anything it cannot settle comes back to Captain. You can say "no pamper" or "no PR" at the start. See [Ship and pamper](ship-and-pamper.md).

### 9. Done

You get one result: what works, what was verified and what was not, the pull requests and their state, every decision Captain made on its own (marked ⚑), and anything parked.

{% hint style="success" %}
**Merging is always yours.** Scico opens and tends pull requests, but never merges one and never pushes to your main or any protected branch.
{% endhint %}

At any time, a **new or changed rule goes back to step 2** for that rule only. Arbiter rewrites its tests, never Captain.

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

It follows the **Scico Layout Method** ([Project docs](../reference/project-docs.md)): four layers in four places. Business rules say what must be true, in plain domain words. The design system says how it looks and moves. Implementation says how the system does it. Decisions say why. The other layers point at rule IDs. A rule never points back at them, so a restyle or a technology change never touches a rule.

| Path | Holds |
|---|---|
| `index.md` | A map of the folder and what is currently open |
| `glossary.md` | One definition for every domain word ("customer", "trial") |
| `scope-and-constraints.md` | What is in and out, deadlines, tech stack |
| `open-questions.md` | Unknowns, and what is assumed meanwhile |
| `business/` | One file per area (`members.md`, `billing.md`), the `BR`, `BH` and `NF` rules, and `access.md` for who can do what |
| `design-system/` | `MASTER.md` (tokens and the motion language), one file per page (with the artifact it was chosen from), shared component specs |
| `implementation/` | `data-model.md`, `interface-contract.md`, `benchmarks.md`, architecture. Each file says which rules it serves |
| `decisions/` | One file per decision (`D-29-roles-per-workspace.md`) with its status, the rules it affects and the alternatives rejected |
| `trace.md` | Generated: every rule, the tests that cover it, and the rules that have none |

The index of `business/`, the index of `decisions/` and `trace.md` are written by `scripts/scico_docs.py`, never by hand; a hook reruns it after every change under `scico/`. The same script checks the layers: it fails when a business rule contains a technical word such as "endpoint" or "JSON", when a rule points at design, or when a generated file is stale.

Each decision is written the moment it is made, and each file has a revision number that goes up on every edit, so any agent knows when to re-read it.

### The `rules/` folder

How code is written here: style, architecture, CI checks, testing, security. It is split into small files so each agent reads only what it needs (Arbiter reads `testing.md`, a scico-agent reads `style.md`). Each rule is one line with what enforces it:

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

"Tests pass" only means something if the scico-agents can't touch the tests. Scico enforces that with hooks, not promises:

* Before each action, a hook blocks the scico-agents from writing test files, updating snapshots, or sealing.
* After each action, a hook compares the test files with a trusted copy kept outside your project and **puts back** anything that changed.
* Every full-suite run checks the tests against that seal.

A scico-agent that thinks a test is wrong never asks you and never edits it. It files a **test-change request** with the rule, the reason and the evidence. Captain passes it to Arbiter, who checks it against the *rule text* and asks one question: could a build that breaks the rule still pass if the test changed as requested? If so it is a shortcut and is rejected. Otherwise Arbiter changes the test itself. "The code doesn't do that" is never a reason.

Every Arbiter is a fresh agent for one job. Reviewers only report, all reading one shared diff; Captain coordinates every fix through scico-agents. While building, only the tests of the rules in play run; the full suite runs after the build and after each round of review fixes.

### Changing a test yourself

You can always edit a test. Then tell Scico to accept it, **in your own terminal** (Claude is blocked from running this):

```bash
npx @thehasnainizhar/scico-plugin seal
```

Type `SEAL` when asked. Without it, the watchdog puts your edit back on Claude's next action. Every full-suite run lists the seals you made.

{% hint style="warning" %}
This protects against an agent under pressure to turn tests green, not against someone determined who is already running as you.
{% endhint %}

## Good to know

**Long sessions.** At a good stopping point Captain saves the cycle's progress. Run `/compact`, and hooks restore the mode, your whole ledger and the `scico/` index, so Captain carries on instead of restarting the questions.

**Skipping steps.** Pure styling, docs or config changes can skip steps 1 and 2. That is Captain's call, and it is flagged. Anything that changes what a user sees or can do, or a speed bar, is never skipped. Step 8 is skipped when the suite is not green, or when you said "no PR".

**UI and design.** For screens and visuals, Scico has design skills that ask about your goal and taste, show a few options, then build. See the project [README](https://github.com/imhasnainizhar/scico-plugin#readme).

**Tokens.** Every agent is fresh and short-lived, and starts at high effort: on sonnet 5.5, except explorer, which starts on haiku 5.5. Captain uses opus 5.5 at medium only for risky work or one retry after a failure, and runs mechanical ScicoBook jobs (merging reviews, drafting the result, writing stubs) on haiku 5.5. After a compaction only the active ledger rows are restored. Skill descriptions are short, and skills load only when a step needs them. While building and fixing, only the affected tests run; the suite runs once, never whole again. Reviewers share one diff, and a re-review reads only what changed. A failed job is retried once, then parked and reported. To compact the context at about 300k tokens, run `npx @thehasnainizhar/scico-plugin compact`.

**Notifications.** If you use Remote Control you hear about: the final result (including any stuck rule), and escalating CI or deploy failures. Never routine progress.

## What next

Working on something where a mistake is expensive, like billing or login? Add [Consensus mode](consensus.md).
