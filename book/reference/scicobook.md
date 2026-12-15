---
description: ScicoBook, the fixed list of jobs Captain hands to scico-agents, and how each one runs.
---

# ScicoBook

ScicoBook is a set of 23 written-down jobs. Each one says, step by step, how a scico-agent (Captain's task executor) does one kind of work: fix a bug, build a slice, reach a speed target, write a CI pipeline, and so on.

It is **not something you call**. Captain picks the right job and names it in the brief to the scico-agent. You never type a ScicoBook job, and it never shows up in your skill list.

## Why it exists

* **Captain stays small.** Captain decides and delegates. Any job with real work in it, such as a refactor, a pipeline, a release build or a long search through history, is handed to a scico-agent. Captain reads back about 8 to 15 lines.
* **scico-agents do not improvise.** The steps are fixed, so a bug fix always starts with a reproduction and a speed target always starts with a baseline measurement.
* **scico-agents never stall or guess.** If a step needs a human (a product decision, a secret, an approval for something irreversible), the scico-agent stops and reports `SKIPPED` with what it finished and what a person must decide. Captain parks that slice, carries on, and tells you in the final result.

## Which model runs a job

scico-agents start on sonnet 5.5 at high effort. The mechanical jobs (`run-checks`, `triage`, `report`, `stub-contract`, and `merge-sync` when there are no conflicts) start on haiku 5.5, because they only merge, copy or fill a template. Captain can promote any job to opus 5.5 at medium for risky or stuck work.

## How a job is named

Captain's brief to the scico-agent has one line, for example:

```
Scicobook: bug-fix
```

The shipping phase is the one exception: `Scicobook: open-pr, then pamper-pr`. The same scico-agent opens the PR and then stays on it ([Ship and pamper](../guides/ship-and-pamper.md)).

The scico-agent reads that one job's file and nothing else from the ScicoBook folder (`skills/scicobook/`). It reports in the usual shape (goal, changed, verified, rules, open) plus the job name and which steps ran.

## The jobs

| Job | Use it for | What the scico-agent does |
|---|---|---|
| `feature-slice` | build one slice to satisfy Arbiter's tests | confirms the tests fail for the right reason, builds one rule at a time, runs only those tests |
| `feature` | a small feature that adds no business rule | sketches the shape, builds it, adds at most two tests; stops if it turns out to change what a user sees |
| `bug-fix` | a defect with a known symptom | reproduces first, finds the cause, fixes it, shows the repro fail before and pass after |
| `refactor` | change structure, keep behavior | one move at a time, tests green before and after each, no test edited |
| `hit-the-target` | reach a number: speed, size, score | measures a baseline, then loops: one change, measure, keep or revert, until the target, the budget or a plateau |
| `review-fix` | apply accepted review findings | a table of finding, fix and proof, then one test run |
| `guard` | make a mistake an agent made, caught in review, impossible to repeat (loads `make-it-impossible`) | picks the highest rung (types, lint, CI check, hook), wires it into CI, shows it failing on the mistake, sweeps existing violations |
| `stub-contract` | write the empty stubs from the contract | every entry point and error type exists and only throws `NotImplemented` |
| `merge-sync` | sync with upstream | merges upstream in, resolves conflicts, runs the affected tests |
| `migration` | schema or data migration | gated steps: reversible, dry run, data checks, code compatibility, drop later |
| `ci-cd` | write or repair a pipeline | small jobs, pinned versions, secrets by name only, no deploy on push |
| `build-artifact` | build, package, release | clean build, verified by running it, checksum recorded, never publishes |
| `incident` | red CI, failed deploy, broken production | follows `scico-fix-devops-in-midnight`; stops for approval on anything it does not allow |
| `forensics` | what happened and who or what caused it | an evidence table where every row cites a source; writes the timeline to a file |
| `prototype` | answer one question | a throwaway spike with a time box, kept out of the real code, reports what to build for real |
| `design-review` | check the built UI against the chosen design | runs the app, compares each screen and animation with `scico/design-system/`, scores each screen, runs the design checklist; changes no code |
| `run-checks` | run tests, the full suite, coverage or the review diff | runs only the commands named, fixes nothing, returns pass/fail and the first errors in 10 lines |
| `open-pr` | turn one finished feature into a pull request | a branch with only its files, small commits, a check that the branch passes alone, a why-first description, then push and PR; never merges |
| `pamper-pr` | look after an open pull request | stays on the PR: reads CI failures and review comments, fixes what is sound inside its files, merges the base in on conflict, replies on threads; stops when healthy, blocked or closed and reports what it could not settle |
| `planning` | turn an approved goal into a plan | slices, order, risks and open questions, written to `.scico/plan.md` |
| `evaluation` | compare candidates | fixes the criteria first, measures each the same way, returns a scorecard and a recommendation |
| `triage` | merge the three reviewers' reports | one deduplicated, sorted findings table (at most 40 rows) |
| `report` | draft the final result | fixed sections: done, verified, not verified, decisions, assumed rules, still red, next |

## Rules every job follows

1. The steps run in order. A step that does not apply is marked `n/a` with a reason.
2. The scico-agent stays inside the files it owns and runs only the affected tests. The full suite runs in Scico's full-suite step.
3. If a step needs a human, the scico-agent reports `SKIPPED` and does not guess or ask you.
4. Jobs that write notes put them in `.scico/` (for example `.scico/forensics/`), never in your code.

## Adding a job

A job is one short Markdown file in `skills/scicobook/`, named for the job, plus a row in the table in `skills/scicobook/SKILL.md`. Keep it to the steps, the stop conditions and what to return. Captain can then name it in a brief.
