# bug-fix

**Reproduce before you touch code.**

1. Write down the symptom, expected result, and the smallest reproduction (command, input, test). Cannot reproduce in two tries → `SKIPPED: not reproducible`, with the evidence you gathered.
2. Is there an Arbiter test for the rule? Run it: it must fail. If none exists and the bug exposes an uncovered case, report `EDGE:` and stop; Captain routes it through the rules.
3. No rule involved (small task): write **one** regression test outside Arbiter's files that fails for the reported reason. If a test would need heavy harness or mocks, use a repro script instead.
4. Find the cause (`interrogate` if it is not obvious after one read). Fix the cause, not the symptom.
5. Rerun the repro: now passes. Revert the fix mentally or actually: it fails again.
6. Run the affected tests. Report: repro command, before output, after output, root cause in one sentence.

Never widen the fix beyond the cause. Never delete the repro.
