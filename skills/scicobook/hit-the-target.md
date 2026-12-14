# hit-the-target

Loop until the target is reached. The brief gives: **the metric, how to measure it, the target value, the iteration budget** (default 8), and the files you may change.

```
measure baseline  →  record it
repeat:
  1. read the numbers, pick the single largest lever
  2. one change, one hypothesis
  3. measure the same way
  4. better → keep, commit-sized, run affected tests
     same or worse → revert at once
  5. log: iteration | change | metric | kept?
until: target reached | budget spent | 3 iterations in a row with no gain
```

| Ending | Report |
|---|---|
| Target reached | final vs baseline, the kept changes, the log |
| Budget spent or plateau | best value reached, what each lever gave, what is left |
| The next lever needs a human plan (API change, dependency, trade-off against a rule, more than the owned files) | `SKIPPED: <lever> needs <decision>`, with the log |

Never trade correctness for the number: the affected tests stay green on every kept change. Never move the target or change how it is measured.
