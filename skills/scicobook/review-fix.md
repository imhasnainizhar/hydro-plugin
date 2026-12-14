# review-fix

Apply the accepted findings from the brief, as one batch.

| Finding | Location | Fix | Verified by |
|---|---|---|---|
| F-n | file:line | one-line change | command |

Rules for the table:
1. Only findings the brief marks `accepted`. A rejected or undecided one is not yours.
2. A `critical`/`bug` fix needs a failing repro first (`bug-fix` steps 1–5).
3. A finding that says a test is wrong → `TEST-CHANGE`, never an edit.
4. A finding that exposes an uncovered case → `EDGE:`, no fix.
5. Do all fixes, then run the affected tests once, then `scico_arena.py verify`.

Report the table with the Verified column filled in.
