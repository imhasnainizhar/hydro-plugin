---
description: Start, steer and stop Scico mode.
---

# Scico mode

## Start and stop

| Do | Result |
|---|---|
| `/scico-mode <task>` | full cycle: rules interview, Co-Chief, tests, build, review, gate |
| ask in chat for "Scico mode" | same; Chief turns mode memory on |
| the model auto-loads the skill | only the **discipline** (TDD, behavior tests, review). No interview, no Co-Chief; Chief says so in one line |
| "stop scico" | mode off. Ledger, `scico/`, `rules/` stay |

## Phase 1: answering rule questions

Chief asks short rounds with proposed defaults. Answer in your own words; accept defaults by saying "defaults are fine". Anything you say that constrains the work is a rule, including preferences ("use pnpm") and corrections ("trials are 14 days, not 30"). Chief records it verbatim, then files it.

Rule kinds in the ledger: `business` (promoted to `BR`/`BH`/`NF`), `working` (how the team works; coding rules go to `rules/` if it is used), `constraint` (scope, limits).

## Phase 2 to 4: tests, build, verdict

You mostly watch. Chief briefs Co-Chief with **pointers** (mode, batch IDs, files to read in order, what changed), not a retelling. Co-Chief reads the files, challenges the rules, then writes red tests and benches. Scico-agents build in parallel; Chief reads their reports and runs `verify`.

## Phase 5: sync and review

1. A scico-agent merges upstream into your branch locally and reruns the suite.
2. `scico-reviewer` (bugs, security) and `gray-hunter` (comments) run.
3. `scico-quality-reviewer` runs last, **unless you said to skip it**.

Every finding goes to `.scico/findings.md` with a severity. Chief accepts or rejects each. Rejecting a `critical`, `bug` or `blocker` needs you.

## Edge cases found late

A review finding that breaks something a rule promises is an **edge** finding. It is fixed only after a rule is added and Co-Chief writes a failing test for it, so the bug can't return unnoticed.

## Long sessions

At a sustainable point Chief writes `.scico/state.md`; you run `/compact`. Hooks restore the state, ledger and `scico/index.md`. In a new session, Co-Chief is re-provisioned from `.scico/cochief-notes.md`.

## Skipping the arena

Pure styling, docs or config can skip phases 1 and 2. That is Chief's call and is logged with a ⚑ flag. Anything that changes what a user sees or can do (a `BH`) or an `NF` bar is never skipped.

## Notifications

With Remote Control: feature done, artifact ready, stuck rule, and escalating CI or deploy failures (SEV1 after the first failed fix, SEV2 after two, SEV3 after three). Never for routine progress.
