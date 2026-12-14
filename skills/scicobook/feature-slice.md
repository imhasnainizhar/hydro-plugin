# feature-slice

1. Read the brief's rules, the contract entries (`IF-xx`) and the stubs you own.
2. Run the affected tests: confirm they fail for the right reason. Not failing for the right reason → report, do not build.
3. Implement the smallest code that passes one rule at a time. Each unit compiles before the next.
4. Run `scico_arena.py test <IDs>` after each rule.
5. Run the lint and CI checks the coding rules list, on your files.
6. `scrub-the-diff` on your change. Report.

Stop when: every listed rule's tests pass. Skip when: a rule is ambiguous or two rules contradict (`EDGE:` / `SKIPPED:`).
