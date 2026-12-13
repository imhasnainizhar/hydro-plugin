---
name: interrogate
description: Interrogate a bug, failure, claim or system by reproducing it, pinning facts, marking each link of the cause chain as verified or assumed, attacking assumptions cheapest-first, and confirming the root cause by toggling the fix. Includes techniques for flaky, environment-specific and heisenbugs. Use for unexplained bugs, "why is this happening", flaky behavior, regressions, or claims that need checking.
---

# Interrogate

Every claim is a suspect until evidence clears it, including your own and the error message's.

## Principles

1. **No repro, no debugging.** Without a reliable reproduction, collect evidence; don't guess fixes.
2. **Verified or assumed.** Every link from input to wrong output is one or the other. Bugs hide in the assumed links.
3. **Cause, not symptom.** Keep asking why until the answer is a decision or defect you can change.
4. **Prove it both ways.** The fix makes the repro pass; reverting the fix brings the failure back.

## Procedure

1. **Reproduce:** smallest steps, script or test that shows it. Note the reproduction rate (10/10, 3/10).
2. **Pin facts:** exact error text, versions, inputs, environment, config, data. When did it start? `git log`, deploy history, `git bisect`.
3. **Draw the chain:** input → each step → wrong output. Mark each link **verified** (seen with your own eyes) or **assumed**.
4. **Attack assumed links, cheapest first:** a log line, an assertion, a debugger breakpoint, printing the actual value, a unit test of that step.
5. **Narrow:** bisect commits, inputs, config or code paths until one change flips the behavior.
6. **Explain:** state the root cause in one sentence, and check that it explains *every* symptom, not just the main one.
7. **Fix and confirm:** a regression test that fails before and passes after; revert to watch it fail again.
8. **Prevent:** if the mistake class can recur, hand it to `make-it-impossible`.

## Techniques by bug type

| Type | Technique |
|---|---|
| Regression | `git bisect run <test-cmd>` |
| Flaky | loop it 50× (`for i in $(seq 50)`), log seed/time/order; suspect time, order, shared state, races, network |
| Works locally, fails in CI/prod | diff env: versions, env vars, locale/timezone, file system case sensitivity, CPU count, memory |
| Heisenbug (disappears when observed) | timing or race; use non-blocking logging, record-replay, or stress with more parallelism |
| Data-dependent | capture the failing input; shrink it to a minimal case |
| Performance | profile first (flamegraph, devtools); never optimize a guess |
| "Impossible" state | find every writer of that state; add an assertion at each write |

## Questioning claims

- Error messages lie by omission: find where they're raised and read the condition.
- "It worked before": prove it, by checking out the old version and running it.
- "Nothing changed": check deps, data, config, infra and time (certificates, DST, year boundaries).
- Agent reports: check the diff and output, not the summary.

## Edge cases

| Situation | Do |
|---|---|
| Can't reproduce at all | Add targeted logging or metrics at the assumed links, ship them safely, and wait for the next occurrence |
| Two bugs tangled | Separate them; fix and verify one at a time |
| Root cause in a dependency | Minimal repro, upstream issue link, local workaround with a link (see `gray-hunter` SPARE rules) |
| Fix works but cause is unexplained | Not done: keep interrogating, or report it as a mitigation, not a fix |
| Business rule ambiguity causes it | It's a rules bug; go to `model-the-business` |

## Output

Root cause (one sentence), evidence chain (verified links with sources), fix, regression test, and prevention proposal.
