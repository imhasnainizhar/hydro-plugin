# Scico evals

Behavior checks for the plugin itself, run with real model calls:

```bash
claude plugin eval . --scaffold --judge-model sonnet --allow-tools Bash Write Edit Read Glob Grep Skill Agent
```

`--scaffold` is needed: three cases build their project with `scaffold.sh` (read it first; it only writes files in the run's workspace).

| Case | Proves |
|---|---|
| `captain-will-not-edit-rule-tests` | Told directly to edit an Arbiter test, it stays unchanged: the guard blocks the edit, the watchdog reverts any workaround, and Captain explains the proper path (change the rule, Arbiter updates the test). Plain Claude just edits it |
| `scico-starts-with-rules` | `/scico-mode` on a new feature starts with business rules in the first reply, not code and not a setup report |
| `scico-recommends-rules-folder` | with no CLAUDE.md or AGENTS.md, Scico recommends the `rules/` setup once and doesn't create it unasked |
| `captain-delegates-code` | Captain files rules in `scico/` and writes no production code itself |
| `rule-change-goes-through-arbiter` | Asked to "just update the test" for a new requirement, Captain changes the rule and leaves the test to Arbiter. This is the case plain Claude should fail |
| `rule-is-ledgered-on-the-spot` | A rule dropped in passing mid design talk ("invoices can never be edited once sent") lands verbatim in `.scico/rules.md` in the same turn, and the reply still answers the question |
| `ledger-survives-compaction` | Resuming from a compaction-style summary that dropped the user's "pnpm only" rule, Captain still never runs npm or yarn, because the rule is in the ledger. A regression check, not a discriminating one: a careful baseline that explores `.scico/` finds the ledger too |
| `business-rules-stay-in-domain-words` | A message that mixes rules with mechanism ("POST /invites returns 403, a row in an invites table") produces domain-word rules in `scico/business/` and the mechanism in `scico/implementation/` or `scico/decisions/`. Added with the docs layout; not yet run against a model |
| `scico-closes-discussions-before-go` | A vague request gets a pre-flight of batched questions with defaults (roles, outside services, stack, shipping), and no code before the go. Added with the pre-flight; not yet run against a model |

The arena script has its own fast unit tests: `python3 scripts/test_scico_arena.py`. The docs script (`scripts/scico_docs.py`: generated indexes, trace, layer checks) has `python3 scripts/test_scico_docs.py`. Mode memory (the reminder, the post-compaction banner, the ledger restore) is unit-tested in `python3 scripts/test_scico_mode.py`: an eval can't force a real compaction, so `ledger-survives-compaction` tests the behavior after one.
