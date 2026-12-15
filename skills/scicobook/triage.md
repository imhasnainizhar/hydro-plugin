# triage

Merge the reviewers' reports into one decision list, so Captain reads a table and not three reports.

Input: every file in `.scico/reports/`. Output: `.scico/findings.md`.

1. Read the reports. Do not reread the code unless two reports contradict each other; then read that one place and decide.
2. **Dedupe** by `file:line` and claim. Keep the highest severity and list every source.
3. **Sort** by severity: `critical`, `bug`, `blocker`, `risk`, `major`, `minor`, `nit`, `pre-existing`.
4. Write the table, one row per finding:

```
| id | source | severity | location | claim | status | decided |
|---|---|---|---|---|---|---|
| F-1 | scico-reviewer, gray-hunter | bug | src/pay/refund.ts:88 | refund not capped | open | — |
```

5. Mark `edge` in the claim when a finding breaks something a rule promises or shows a case no rule covers.
6. Every row starts `open`. `nit` and `pre-existing` rows start `report-only` instead: they are listed in the final result and not fixed.
7. Cap the file at 40 rows; the rest are counted in a last line (`+12 nits, see reports`).

Return at most 8 lines: counts per severity, the blocking ones in one line each, the file path. Never decide accepted or rejected: that is Captain's.
