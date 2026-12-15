<p align="center">
  <img src="docs/banner.svg" alt="Scico: an intelligent team of agents in Scico Mode" width="100%">
</p>

Scico is a Claude Code plugin that runs a team of agents. A Captain talks to you and plans. A neutral Arbiter writes the tests. Builders write the code. Code counts as done only when it passes tests its authors did not write.

## Where it comes from

Scico starts from [pstack](THIRD-PARTY-NOTICES.md), Lauren Tan's (poteto) skill collection for coding agents. pstack gets a lot right: small, sharp skills, fresh subagents, proof over claims. Scico keeps that taste and takes aim at two gaps in agent workflows built from skills alone:

- **No TDD by default.** A test-first skill is advice. It is used when the user asks or the test path looks cheap, so most agent work ships on tests the agent wrote after the code, to match the code. Scico: Business rules come first. An independent **Arbiter** writes tests from the rules before any builder starts, and each test is seen failing for the right reason
- **No enforcement.** A skill an agent can ignore is not a guarantee. Under pressure to go green, an agent edits the test, skips it or loosens it. Scico: **Hooks**: builders cannot write the tests, a watchdog reverts any change to them, a gate checks the seal, coverage and the suite, and nothing ships past a red gate

The rest is what reliable automation needs: every agent spawned fresh for one job, decisions saved in files so compaction cannot lose them, only the affected tests while working and the full suite once at the gate, and one conversation at the start and one result at the end.

Credit for the skills Scico adapted is in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). Long-form docs: [book/](book/README.md).

## Install

```bash
npx @thehasnainizhar/scico-plugin
```

Then type `/scico-mode` in a Claude Code session. The installer installs Python 3 if it is missing (Scico's hooks need it); by hand, check `python3 --version` or install with `xcode-select --install` (macOS), `winget install -e --id Python.Python.3.13` (Windows), `sudo apt install -y python3` (Debian, Ubuntu) or `sudo dnf install -y python3` (Fedora).

To compact the context at about 300k tokens instead of the default, run `npx @thehasnainizhar/scico-plugin compact` (it writes one `env` entry to your user settings and prints it).

## The agents

Scico has 8 agents

| Agent | Role |  Default Model |
|---|---|---|
| **Captain** | Your main chat: talks to you, plans, writes the business rules into `scico/`, orchestrates. Writes no production code. | your session |
| **Arbiter** | Neutral tests and benches from the rules, rule challenges, verdicts, test-change rulings. Writes only tests. | sonnet 5.5, high |
| **scico-agent** | The builders. Each takes a brief and one **scicobook** task (19 fixed jobs, listed in [ScicoBook](book/reference/scicobook.md)). Big tooling and git jobs, merging reviews and drafting the result go here. | sonnet 5.5, high |
| **explorer** | Every search and every finding. Read-only. | haiku 5.5, high |
| **scico-reviewer** | Bugs, security problems and broken rules. Read-only. | sonnet 5.5, high |
| **gray-hunter** | Code comments: decides which should go. Read-only. | sonnet 5.5, high |
| **scico-quality-reviewer** | Maintainability audit. Optional, read-only. | sonnet 5.5, high |
| **consensus-reviewer** ×2 | Only under `/scico-consensus`: two blind voters on the committed diff. Read-only. | sonnet 5.5, high |

The three reviewers read one shared diff, have no shell, write their full report to `.scico/reports/` and return ≤10 lines.

Every agent is spawned fresh for one job and ends with it. Every agent starts at high effort on sonnet 5.5, except explorer, which starts on haiku 5.5. Captain may promote one spawn (haiku to sonnet to at most **opus 5.5 at medium effort**) for risky, stuck or thin-result work, and runs mechanical jobs (`triage`, `report`, `stub-contract`, a conflict-free `merge-sync`) on haiku 5.5. The table of signals is in [delegating.md](skills/scico-mode/references/delegating.md).

## How it works

```
you ──► /scico-mode ──► Captain

 1 RULES     Captain + you agree the rules, filed in scico/; Arbiter challenges them; you say go
 2 TESTS     Arbiter writes sealed, failing tests from the rules
 3 BUILD     scico-agents write the code (parallel when slices are independent)
 4 VERDICT   affected tests rerun: RED goes back to 3
 5 REVIEW    one agent syncs with upstream and writes the diff; three reviewers read that one diff
 6 REFACTOR  all fixes batched, then ONE new verdict
 7 GATE      the only full-suite run, plus seal, coverage, findings, CI: RED goes back to 3, GREEN is done
 8 CONSENSUS only with /scico-consensus: two blind reviewers must both approve

A new or changed rule, at any time, goes back to 2.
```

**Tests that matter.** The test budget (in [tdd](skills/tdd/SKILL.md)) gives each rule a happy, a boundary and a forbidden test, 1–2 for a behavior, one check for a performance bar, and one regression test or none for a small task. A test earns its place by naming the bug only it would catch.

**Decisions that survive.** `.scico/rules.md` holds every rule you state, verbatim, written before Captain replies. `scico/` holds the precise version, one small file per category. Hooks put the mode, the ledger and the index back after compaction.

**Phase marker.** `scico_arena.py` writes `.scico/phase` (`RED` while tests are expected to fail, `GREEN` once they pass), so a project's own Stop or lint hook can stand down during red ([hooks/README.md](hooks/README.md#the-phase-marker-other-hooks-stand-down-while-tests-are-red)).

**Critical work: `/scico-consensus`.** Adds phase 8: no PR is opened or merged and nothing is pushed to a protected branch until two fresh, blind reviewers approve the same committed diff and the gate is green at that commit. Hooks enforce it for every agent. Only you start it, and only you turn it off.

## ScicoBook

ScicoBook is a fixed list of 19 written-down jobs for the builders: `feature-slice`, `feature`, `bug-fix`, `refactor`, `hit-the-target`, `review-fix`, `guard`, `stub-contract`, `merge-sync`, `migration`, `ci-cd`, `build-artifact`, `incident`, `forensics`, `prototype`, `planning`, `evaluation`, `triage` and `report`. Captain names one in the brief (`Scicobook: bug-fix`) and a scico-agent follows its steps. You never call them. They keep Captain's own load small, because all the real work (including big tooling and git jobs) happens in builders, and a job that needs a human ends with `SKIPPED` and a reason instead of a guess. Each job is one short file in [skills/scicobook/](skills/scicobook/SKILL.md); the full page is [book/reference/scicobook.md](book/reference/scicobook.md).

## Skills

Sorted by importance, most important first (also printed at session start from [skills/INDEX.md](skills/INDEX.md)). Descriptions are short so they cost little on every prompt; the body loads only when the skill is used. **\*** marks internal skills, preloaded into agents and never called.

| # | Skill | What it does |
|---|---|---|
| 1 | `scico-mode` | The cycle itself and Captain's role: rules, tests, build, verdict, review, refactor, final gate |
| 2 | `scico-swarm` | Parallel scico-agents on independent slices; automatic in Scico mode |
| 3 | `scico-consensus` | `/scico-consensus` only: two blind reviewers must approve before any PR or protected push |
| 4 | `rules-of-the-game` | The rulebook with you: testable business rules (BR), behaviors (BH) and quality bars (NF) |
| 5 | `data-of-the-game` | Entities, constraints, indexes and safe migrations from the rulebook |
| 6 | `architect` | Two shapes, one pick, signatures before code |
| 7 | `tdd` | Red, green, refactor, with a test budget and an edge-case sweep |
| 8 | `scico-no-peeking-under-the-hood` | Test behavior, not implementation |
| 9 | `fix-merge-conflicts` | Resolve by intent, hunt semantic conflicts, prove with tests |
| 10 | `sharpen` | Make a task deeper, then rewrite the prompt |
| 11 | `figure-it-out` | Make something work when no hint or documentation exists |
| 12 | `interrogate` | Reproduce a bug, then debug it through the review agents |
| 13 | `make-it-impossible` | Guard a mistake class with types, compiler, lint or hooks |
| 14 | `reframe` | Teach the expert words for what you are building |
| 15 | `first-principal` | Rebuild from fundamentals; keep a convention only where it pays |
| 16 | `recall` | Find what was already decided before deciding again |
| 17 | `scico-design` | One UI skill: method (goal, taste, directions), flows, saved tokens, studio mode |
| 18 | `scico-motion` | Motion personality, then each animation |
| 19 | `design-to-code` | Build a finished design faithfully, with proof |
| 20 | `artifact` | Pre-build only: tryable options and prototypes that open in any browser, built by a scico-agent |
| 21 | `scrub-the-diff` | Strip AI clutter from a code diff without changing behavior |
| 22 | `say-it-plain` | Rewrite machine-sounding prose into plain, specific text |
| 23 | `technical-writing` | Docs, READMEs, RFCs, PR text and commit messages; keeps business rules, implementation and decisions in three different places |
| 24 | `recipe-pls` | Append-only decision log with evidence and review flags |
| 25 | `make-pr-baby-like` | Easy-to-review pull requests |
| 26 | `what-did-we-done` | A short status update of what shipped |
| 27 | `reflect` | Turn misses into guards or skill edits |
| 28 | `scico-fix-devops-in-midnight` | CI and deploy triage by severity, safe fixes, incident report |
| 29 | `create-verification-skill` | Generate a project skill that proves the app runs |
| 30 | `maintain-verification-skill` | Keep that skill true without hiding app bugs |
| 31 | `typescript-bestie` | Strict types, unions, boundary validation (loads only for `.ts`/`.tsx`) |
| 32 | `rust-bestie` | Rust standards plus rust-analyzer navigation and diagnostics (loads only for `.rs`) |
| 33 | `arena-of-legends` | \* The law between Captain's side and Arbiter |
| 34 | `scicobook` | \* The 19 fixed jobs scico-agents run: `feature-slice`, `feature`, `bug-fix`, `refactor`, `hit-the-target`, `review-fix`, `guard`, `stub-contract`, `merge-sync`, `migration`, `ci-cd`, `build-artifact`, `incident`, `forensics`, `prototype`, `planning`, `evaluation`, `triage`, `report` |
| 35 | `scico-agent` | \* A builder's boundary |
| 36 | `scico-secure-context-from-monster` | \* The rules ledger and keeping the context lean |
| 37 | `scico-review` | \* Rubric for the bug and security reviewer |
| 38 | `scico-quality-review` | \* Rubric for the maintainability reviewer |
| 39 | `gray-hunter` | \* Rubric for the comment hunter |
| 40 | `consensus-protocol` | \* The blind voters' law |

## Hooks

- **`SessionStart`** (`skill-index.sh`, `restore-state.sh`, `scico_mode.py`): prints the skill priority index; puts `.scico/state.md`, the mode and the ledger back after compaction
- **`UserPromptSubmit`, `PostToolUse` (Bash)** (`scico_mode.py`): remembers Scico mode per session and reminds Captain to ledger every rule
- **`PreCompact`** (`snapshot-state.sh`): writes `.scico/snapshot.md` with mechanical facts as a backup
- **`PreToolUse` (every tool)** (`scico_arena.py guard`): blocks Captain's side from writing Arbiter's tests, Arbiter from writing production code, reviewers from writing anywhere but `.scico/reports/`, and any subagent from prompting you
- **`PostToolUse` (every tool)** (`scico_arena.py watch`): seals Arbiter's changes; reverts any other change to its files from a trusted copy and logs it

`scico_arena.py` commands: `seal`, `verify`, `coverage`, `test <IDs>` (only the tests of those rules), `diff` (the shared review diff), `phase`, `gate` (the full suite, plus the docs check). More: [hooks/README.md](hooks/README.md).

`scico_docs.py` commands: `index`, `trace`, `check`, `all`. They write the generated indexes and the trace, and check the three doc layers ([Project docs](book/reference/project-docs.md)).

### Changing a test yourself

The hooks only stop Claude. Edit the test in your editor, then run `npx @thehasnainizhar/scico-plugin seal` in your own terminal and type `SEAL`. It is refused outside a person's terminal, and the final gate lists every use.

## Layout

```
.claude-plugin/   plugin.json, marketplace.json
agents/           7 agent files (8 agents with Captain)
skills/<name>/    SKILL.md (+ references/; scicobook holds its task files beside SKILL.md)
hooks/            hooks.json and scripts
scripts/          scico_arena.py, scico_docs.py, scico_consensus.py, scico_mode.py and their tests
evals/            behavior evals (claude plugin eval)
```

Testing Scico itself: [evals/README.md](evals/README.md).
