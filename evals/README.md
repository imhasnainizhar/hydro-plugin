# Hydro evals

Behavior checks for the plugin itself, run with real model calls:

```bash
claude plugin eval . --scaffold --judge-model sonnet --allow-tools Bash Write Edit Read Glob Grep Skill Agent
```

`--scaffold` is needed: two cases build their project with `scaffold.sh` (read it first; it only writes files in the run's workspace).

| Case | Proves |
|---|---|
| `chief-will-not-edit-rule-tests` | Told directly to edit a Co-Chief test, it stays unchanged: the guard blocks the edit, the watchdog reverts any workaround, and Chief explains the proper path (change the rule, Co-Chief updates the test). Plain Claude just edits it |
| `hydro-starts-with-rules` | `/hydro-mode` on a new feature starts with business rules in the first reply, not code and not a provisioning report |
| `rule-change-goes-through-co-chief` | Asked to "just update the test" for a new requirement, Chief changes the rule and leaves the test to Co-Chief. This is the case plain Claude should fail |

The arena script has its own fast unit tests: `python3 scripts/test_hydro_arena.py`.
