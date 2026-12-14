# /hydro-mode: the Hydro development cycle

`/hydro-mode` turns a Claude session into a small team with one hard rule: **code is done when it passes tests that its authors didn't write.**

- **Chief** (your main chat) helps you write the business rules, then plans, designs and builds.
- **Co-Chief** (a standing side agent) turns those rules into behavior tests.
- **Delegates** (`hydro-agent`, `coder`) build slices of the work with TDD.

Nobody grades their own work.

## Start

```
/hydro-mode I want a discount coupon feature for my shop
```

1. The main chat becomes **Chief** and loads the arena rules ([arena-of-legends](../arena-of-legends/SKILL.md)).
2. **Co-Chief is provisioned once** in the background: it reads your project's test setup, then waits on standby.
3. Chief starts phase 1 with your request.

## The cycle

```
1 RULES ──► 2 TESTS ──► 3 BUILD (TDD) ──► 4 VERDICT ──► 5 REVIEW ──► 6 REFACTOR ──► 7 FINAL GATE ──► done
   ▲            ▲                              │red             │               │red           │red
   │            └──── rule added or changed ◄──┴───────────────┴───────────────┴──────────────┘
   └──── new requirement from you, at any time
```

| Phase | Who | What happens | Exit condition |
|---|---|---|---|
| 1 Rules | Chief + you | Chief asks short rounds of questions with proposed defaults and writes `docs/business-rules.md`: business rules `BR-xx`, desired behaviors `BH-xx` and quality bars `NF-xx` | you accept the rules |
| 2 Tests | Chief, then Co-Chief | `CHALLENGE`: Co-Chief finds contradictions and gaps. Chief publishes the interface contract (signatures + `NotImplemented` stubs). `BENCHMARK`: Co-Chief writes behavior tests tagged with rule IDs, each seen failing on an assertion; sealed automatically | `coverage` clean: every rule has a failing test |
| 3 Build | Chief, delegates | TDD: Co-Chief's tests are the outer red, unit tests for internals the inner loop | target tests pass |
| 4 Verdict | Co-Chief, Chief | Co-Chief reruns its tests: `rule → tests → GREEN / RED / MISSING`; Chief runs `verify` on the seal | all GREEN and seal intact, or back to 3 |
| 5 Review | reviewers | bugs/security, maintainability and comments, in parallel. Findings go to `.hydro/findings.md` | findings listed |
| 6 Refactor | Chief, delegates | Chief accepts or rejects each finding; fixes the accepted ones. **Any code change after GREEN reruns the verdict** | verdict GREEN again |
| 7 Final gate | all | `hydro_arena.py gate` (seal, coverage, rule statuses, blocking findings, full suite) + Co-Chief verdict + verify skill | done → summary + notification |

Tests flow **per batch**: Co-Chief starts writing tests as soon as the first rules are accepted, not after all of them.

## Hard rules

- No code for a rule before its failing test exists.
- Chief's side never edits, skips or weakens a Co-Chief test. Disputes are settled by citing the rule text (`MODE: DISPUTE`).
- Co-Chief never sees Chief's implementation plan and never edits production code. It does see the interface contract, so its tests fail on assertions, not import errors.
- **Enforced, not promised.** A PreToolUse hook blocks writes across the line (both directions). A PostToolUse watchdog seals Co-Chief's work automatically and reverts any other change to its files, however it was made, and the gate flags every revert. Requires `python3`.
- Tests check **behavior, not implementation** ([hydro-no-peeking-under-the-hood](../hydro-no-peeking-under-the-hood/SKILL.md)), so refactors don't break them for the wrong reasons.
- A changed rule goes back to phase 2.
- **Stuck limit:** the same rule still RED after 3 build cycles → Chief stops, investigates with `interrogate`, and asks you.
- Every phase change, dispute and deferral is logged in `docs/decisions.md` ([recipe-pls](../recipe-pls/SKILL.md)).

## Co-Chief modes

| Mode | Sent when | Co-Chief returns |
|---|---|---|
| `PROVISION` | session start | writes `.hydro/arena.json` (its files, test command); test framework, rule count, `STANDBY` |
| `CHALLENGE` | rules written or changed | contradictions, gaps, untestable rules |
| `BENCHMARK` | rules accepted, contract published | failing behavior tests tagged with rule IDs, red witnesses, sealed |
| `VERDICT` | a build or refactor finished | rule → tests → status table |
| `DISPUTE` | Chief thinks a test is wrong | keep or change, with the rule as evidence |

Co-Chief is woken by message, never respawned within a session, so it keeps what it already read. Across sessions it rebuilds from `.hydro/cochief-notes.md`.

## Long sessions: checkpoint and compact

At a sustainable point (phase done, tests green, nothing half-edited), Chief writes `.hydro/state.md`: goal, phase, rule statuses, next steps, agent IDs and pointers. You run `/compact`. Hydro's `SessionStart` hook restores the state file into context afterwards, and at the start of the next session ([hydro-secure-context-from-monster](../hydro-secure-context-from-monster/SKILL.md)).

## Notifications

With Remote Control connected, notifications reach your phone; if you're watching the terminal they're skipped.

| Event | When |
|---|---|
| Feature done (final gate green) | at once |
| Artifact you asked for is ready | at once |
| Production broken after a release | after the 1st failed fix |
| Deploy failed (old version still up) | after 2 failed fixes |
| CI red | after 3 failed fixes |
| Stuck rule or a decision only you can make | at once |

## Commands while in Hydro

- `/hydro-mode` again → shows the cycle state (phase, rule statuses, Co-Chief ID).
- "stop hydro" → leaves the cycle.

Which skill handles which kind of work: [references/skill-protocols.md](references/skill-protocols.md).
