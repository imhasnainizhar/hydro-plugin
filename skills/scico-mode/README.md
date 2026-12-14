# /scico-mode: the Scico development cycle

`/scico-mode` turns a Claude session into a small team with one hard rule: **code is done when it passes tests that its authors did not write.**

| Role | Does |
|---|---|
| **Captain** (your main chat) | talks to you, plans, writes the business rules, keeps every decision in `scico/`, delegates. Writes no production code |
| **Arbiter** | neutral tests and benches from the rules, rule challenges, verdicts. A fresh agent per job |
| **scico-agents** | the builders: every slice, fix, sync, CI/CD and artifact job, by `scicobook` task, in parallel when slices are independent |
| **explorer** | every search and finding |
| **Reviewers** | `scico-reviewer`, `gray-hunter`, `scico-quality-reviewer` read one shared diff |

Nobody grades their own work. Every agent starts at high effort, on sonnet 5.5 except explorer, which starts on haiku 5.5. Captain promotes one spawn (haiku to sonnet to at most opus 5.5 at medium) only for risky, stuck or thin-result work, and runs mechanical scicobook jobs on haiku 5.5 (`references/delegating.md`).

## Start

```
/scico-mode I want a discount coupon feature for my shop
```

Captain starts discovery in the same reply: what app, which features, then rules with recommended defaults. You talk at the start; you get one result at the end.

## The cycle

```
1 RULES ─► 2 TESTS ─► 3 BUILD ─► 4 VERDICT ─► 5 SYNC & REVIEW ─► 6 REFACTOR ─► 7 FINAL GATE ─► done (8 CONSENSUS if /scico-consensus)
   ▲           ▲                      │ red          │                │ red          │ red
   └───────────┴── rule added or changed ◄───────────┴────────────────┴──────────────┘
```

While working, only the tests of the rules in play run (`scico_arena.py test BR-04`). The full suite runs once, at the final gate. Reviewers read `.scico/review.diff`, written once after the sync. Review, slop and sync fixes are batched into a single new verdict.

The full cycle is in [SKILL.md](SKILL.md); where each decision lives is in [references/scico-folder.md](references/scico-folder.md).
