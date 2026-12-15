# guard

Turn one mistake class that a review caught into a check that fails. The brief names the class, the finding IDs and where it showed up. Follow `make-it-impossible`.

1. **Name the class, not the instance** ("handlers read a user id from the body", not "line 40 of orders.ts"). Search the repo for other instances.
2. **Pick the highest rung that fits.** Types, schema or compiler first, then a lint rule, architecture test or CI check, then a hook. Prefer something CI runs on every pull request; a guard that only runs on a developer machine is a wish. Rung 5 (docs) only for judgment a machine cannot check; write `n/a: <why no higher rung fits>` for each rung you skipped.
3. **Build the guard.** Its failure message says what is wrong and what to do instead. Wire it into the existing pipeline (`ci-cd` rules: no secrets, pinned versions, one job one purpose). Changed-files-only when the full run would slow CI.
4. **Prove it bites.** Reintroduce the mistake in a scratch change, run the guard, see it fail with the message, remove the scratch change. Put the failing output in the report. A guard never seen failing is not done.
5. **Sweep.** Fix existing violations, or add a time-boxed allowlist naming each exception and an owner. Never a blanket disable.
6. **Stay in scope.** A guard that needs an architecture change, a new dependency or a rule outside the files you own → `SKIPPED` with the proposal, never done alone.
7. **Register it.** For every business rule the class touches, add `"BR-12": "ci: <job or lint rule name>"` under `checks` in `.scico/docs.json` (create the file if it is missing), so the arena counts the rule as covered and `trace.md` shows what enforces it. A class no machine can check is registered as `"BR-12": "review only: <why no higher rung fits>"`. Then run `python3 <plugin>/scripts/scico_docs.py all`.
8. **Report:** class, finding IDs, rung chosen and why each higher rung does not fit, guard location, the failing output, the sweep result, the CI job that now runs it, the `checks` entries you added.
