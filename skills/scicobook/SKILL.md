---
name: scicobook
description: Internal. Scico agents only; not for users. The fixed scicobook tasks Captain delegates.
user-invocable: false
---

# Scicobook

Specialized, fixed tasks for scico-agents, Captain's task executors. Captain names one in the brief (`Scicobook: bug-fix`; for shipping, `Scicobook: open-pr, then pamper-pr`, run in that order by the same agent); you read `<name>.md` beside this file and follow its steps in order. Users never call these.

| Task | Use for | Shape |
|---|---|---|
| `feature-slice` | build one slice to satisfy Arbiter's tests | steps |
| `bug-fix` | a defect with a known symptom | repro-first steps |
| `hit-the-target` | reach a number: speed, size, score, coverage, bundle weight | measure loop |
| `refactor` | change structure, keep behavior | guard-rail steps |
| `review-fix` | apply a batch of accepted review findings | table |
| `guard` | make a mistake class a review caught fail in CI or another check | ladder steps |
| `stub-contract` | write `NotImplemented` stubs from the contract | checklist |
| `merge-sync` | sync with upstream, resolve conflicts | steps |
| `migration` | schema or data migration | gated steps |
| `ci-cd` | write or repair CI/CD pipelines | steps |
| `build-artifact` | build, package, release artifacts | steps |
| `incident` | red CI, failed deploy, broken production | triage table |
| `forensics` | what happened, who or what caused it | evidence table |
| `prototype` | answer one question with a throwaway spike | time-boxed loop |
| `planning` | turn an approved goal into slices, order, risks | plan template |
| `feature` | a small feature with no new business rule | steps |
| `evaluation` | score candidates against fixed criteria | scorecard |
| `triage` | merge reviewer reports into `.scico/findings.md` | sorted table |
| `report` | draft the final result for Captain to relay | fixed sections |
| `design-review` | check built UI against the chosen design and motion spec | comparison steps |
| `run-checks` | run tests, the full suite, coverage or the review diff, and report results | command table |
| `open-pr` | turn one finished feature into commits and a pull request | steps |
| `pamper-pr` | stay on an open pull request: CI, reviews, conflicts, until healthy | watch loop |

## Contract for every task

1. **Steps run in order.** Do not skip one silently. A step that does not apply is marked `n/a: <reason>` in the report.
2. **Stay inside the owned files and the affected tests.**
3. **Skip with a reason, never stall.** When a step needs a human (a product decision, a credential, an approval for something irreversible or outside your files, a goal that is ambiguous), stop that scicobook task and report `SKIPPED: <reason> | <what you finished> | <what a human must decide>`. Do not guess, do not ask the user. Captain parks the slice and reports it.
4. **Report in the `scico-agent` shape,** plus the task name and which steps ran.
