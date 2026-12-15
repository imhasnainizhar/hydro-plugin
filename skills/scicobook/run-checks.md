# run-checks

Run the checks the brief names and report the results, so Captain never fills its context with test output. You fix nothing and edit nothing, except a commit when the brief asks for one.

`ARENA` = `python3 <plugin>/scripts/scico_arena.py`, run from the project root.

| Brief asks for | Run | Does |
|---|---|---|
| a rule check | `ARENA verify` then `ARENA test <IDs>` | seal intact; only the tests tagged with those rules |
| coverage | `ARENA coverage` | every active rule has a tagged test with its kinds; no dead tags |
| the full suite | `ARENA gate` | seal, coverage, rule statuses, open `critical`/`bug`/`blocker` findings, docs check, the **full suite** |
| a review diff | `ARENA diff [base]` | writes `.scico/review.diff`; with a base commit, only what changed since it |
| a commit first | `git add -A && git commit -m "<brief's message>"`, then the checks | the tree must be clean for `/scico-consensus` votes |

1. Run exactly what the brief names, in that order. Never `--no-tests`, never a filter the brief did not give, never a flag that defeats the runner's cache (`--force`, `--no-cache`, `--runInBand`). Do not run tests of code that does not depend on what changed; the brief may bundle several checks, git reads and a commit into one run.
2. A command that fails is the result, not a problem to solve. Do not rerun it to get green; rerun once only if the output says flaky, and report both runs.

Return at most 10 lines: each command and PASS or FAIL; the failing rule IDs or check names; the first error line of each failure; every `⚑` line `gate` printed; the diff's stat line.
