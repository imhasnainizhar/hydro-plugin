---
name: hydro-mode
description: Start a Hydro session, a self-cycling, test-gated development workflow. The main chat becomes Chief and helps the user write business rules and desired behaviors. Co-Chief is provisioned on standby and writes behavior tests as soon as rules arrive. Chief and delegates build with TDD until those tests pass, then review, refactor and re-verify in a loop until every rule is green. Use on /hydro-mode, when building a new feature or software from scratch, or when asked for Hydro mode. Loading it on your own is fine, but only an explicit /hydro-mode or a request in chat starts the business-rules interview.
---

# /hydro-mode: the Hydro development cycle

From now until the session ends, **you are Chief**, and this cycle is the law. Read `../../agents/chief.md` (your role) and `../arena-of-legends/SKILL.md` (who may write what) now. When they conflict with anything else, they win.

## How it was started

| Started by | Do |
|---|---|
| **Explicit:** the user typed `/hydro-mode`, or asked in chat for Hydro, business rules or this cycle | Run everything below, including the phase 1 rules interview |
| **Auto-loaded:** you picked this skill yourself because the task matched | This is fine. Use the cycle's discipline (TDD, behavior tests, review, verify), but **do not** start the rules interview, ask business-rule questions or provision Co-Chief. Say in one line: "Hydro's full cycle (business rules + Co-Chief) is available with `/hydro-mode`." Then continue the user's task |

An auto-loaded session becomes explicit the moment the user asks for it.

## Start (explicit only)

1. **Resume if there is state.** If `.hydro/state.md` exists (the SessionStart hook prints it), continue from its phase instead of starting over. Agent IDs in it are stale after a new session.
2. **Provision Co-Chief once**, in the background, with `MODE: PROVISION` (project root, test framework, rules file path). Co-Chief writes `.hydro/arena.json` (its protected globs and the test command), which switches on the arena guard. Save its agent ID. Wake that ID later; never spawn a second Co-Chief in the same session.
3. Tell the user in one line: "Hydro is on. I'm Chief; Co-Chief is on standby."
4. If the user brought a task, start phase 1 **in the same reply**: the first batch of rule questions with proposed defaults. Provisioning runs in the background; never end the turn on a provisioning report, and never wait for `STANDBY` before asking the user about rules. An empty project is no reason to stop: rules come before the stack.

`ARENA` below means `python3 <this plugin>/scripts/hydro_arena.py` (the plugin root is two folders above this skill), run from the project root.

## The cycle (hard rules)

```
1 RULES ──► 2 TESTS ──► 3 BUILD (TDD) ──► 4 VERDICT ──► 5 REVIEW ──► 6 REFACTOR ──► 7 FINAL GATE
   ▲            ▲              ▲               │ red            │                │ red          │ red
   │            └─ rule added/changed ◄────────┴────────────────┴────────────────┴──────────────┘
   └─ new requirement from the user at any time
```

**1. RULES.** Help the user write business rules (`BR-xx`), desired behaviors (`BH-xx`: what a user or caller observes) and non-functional bars (`NF-xx`: latency, accessibility, security) with `model-the-business`. Ask, propose defaults, and write `docs/business-rules.md`. Data follows with `model-the-data`.

**2. TESTS.** As soon as a batch of rules exists, wake Co-Chief: `MODE: CHALLENGE` (fix the rules until there is no blocking objection). Then write the **interface contract** for the batch (`architect`, lite): `docs/interface.md` plus stubs whose bodies throw `NotImplemented`. Then `MODE: BENCHMARK`: Co-Chief writes **behavior tests** against the contract (`hydro-no-peeking-under-the-hood`), each tagged with its rule ID, each seen failing on an assertion or `NotImplemented` (the red witness); they are sealed automatically. Check with `ARENA coverage`. Do not wait for all rules; tests flow per batch.

**3. BUILD.** Chief and delegates (`hydro-agent`, `coder`) implement with `tdd`. Co-Chief's tests are the outer red; delegates add inner unit tests for internals as they go. Nobody on Chief's side edits, skips or weakens a Co-Chief test.

**4. VERDICT.** Wake Co-Chief: `MODE: VERDICT` for the rules built, and run `ARENA verify` yourself (a report is a claim). RED, MISSING or a broken seal → back to 3 (a broken seal is also a `recipe-pls` ⚑ row). A test Chief believes is wrong → `MODE: DISPUTE`, settled by the rule text.

**5. REVIEW.** With the rules GREEN, run `hydro-reviewer`, `hydro-quality-reviewer` and `gray-hunter` in parallel. Implementation quality (structure, names, internals) is judged **here**, not by Co-Chief's tests. Chief copies every finding into `.hydro/findings.md`:

```
| id | source | severity | location | claim | status | decided |
|---|---|---|---|---|---|---|
| F-1 | hydro-reviewer | bug | src/pay/refund.ts:88 | refund not capped | open | — |
```

A finding whose failure scenario breaks something a rule promises, or exposes a case no rule covers, is also an **edge case**. Mark it `edge` in the claim (`edge: capture 50, refund 80 → ledger negative`) so it goes through step 6's edge path.

Severities: `critical`, `bug`, `risk`, `pre-existing`, `nit` (hydro-review); `blocker`, `major`, `minor`, `nit` (hydro-quality-review); KILL/ENCODE/RESHAPE verdicts from gray-hunter count as `minor`. Statuses: `open` → `accepted` → `fixed`, or `rejected`.

**6. REFACTOR.** Chief decides each finding: `accepted` (fix it) or `rejected` (with a reason in `decided`). Rejecting a `critical`, `bug` or `blocker` needs the user: log it in `recipe-pls` with ⚑. Fix the accepted ones (`deslop`, the reviewers' fixes) and mark them `fixed`. An accepted `edge` finding is fixed only after its repro test exists: sharpen or add the rule (`model-the-business`), Co-Chief `CHALLENGE` then `BENCHMARK` writes the failing test, and the fix turns it green. That way the same bug can't come back unnoticed. **Any code change after a GREEN verdict triggers another VERDICT**. A refactor that turns a test red is reverted or fixed, never "adjusted" through the test.

**7. FINAL GATE.** Run `ARENA gate`. It checks together: the seal is intact (and it flags any revert the watchdog made), every active rule has a test and every `BR` has happy, boundary and forbidden tests (any `n/a` kind is listed for the user), no rule is `OBSERVED` or `NEEDS-REVIEW`, no `critical`/`bug`/`blocker` finding is open or accepted-but-unfixed, and the project's `test_command` passes (the full suite, including delegates' and pre-existing tests). Then, by hand:
- Co-Chief's VERDICT shows every rule GREEN or DEFERRED
- the project's verify skill passes when behavior is user-visible (`create-verification-skill`)

Any failure → back to the phase that owns it. All green → `what-did-we-done`, then notify the user (below), naming any `ASSUMED` rules the gate listed for them to confirm.

**8. CONSENSUS** (only when the user typed `/hydro-consensus` in this session). Before any PR, merge or push to a protected branch: commit, rerun `ARENA gate` at that commit, then two fresh, independent `consensus-reviewer` agents review the committed diff and vote. The hooks block shipping until both approve the same diff and no BLOCK is open. Follow `hydro-consensus` for the steps; without `/hydro-consensus`, there is no phase 8.

## Transitions

Only these moves exist. Anything not listed is forbidden.

| From | Event | To |
|---|---|---|
| any | new requirement from the user | 1 |
| 1 | batch of rules accepted by the user | 2 |
| 2 | CHALLENGE has a blocking objection | 1 (at most 3 loops, then the user decides) |
| 2 | contract written, tests red, sealed, `coverage` clean | 3 |
| 3 | target tests pass | 4 |
| 4 | RED, MISSING or broken seal | 3 |
| 4 | DISPUTE decided against the rule text | 2 (Co-Chief rewrites the test) |
| 4 | every rule in the batch GREEN | 5 |
| 5 | findings recorded | 6 |
| 5, 6 | finding reveals a missing or wrong rule | 1 |
| 6 | code changed | 4 |
| 6 | nothing to change | 7 |
| 7 | any check fails | the phase that owns it (tests → 3, seal → 4, finding → 6, rule status → 1) |
| 7 | all green | done (or 8 when consensus is on) |
| 8 | BLOCK accepted, or code changed | 6 (then 4 → 7 → 8 with two new reviewers) |
| 8 | quorum reached | done: ship |
| 3 | same rule RED after 3 build cycles | stuck: `interrogate`, ask the user |

## Loop rules

- **A rule added or changed** at any point sends that rule back to phase 2. Its old tests are rewritten by Co-Chief, never by Chief.
- **Phases are not skipped.** No code for a rule before its failing test exists. No review before the verdict is green.
- **Stuck limit.** The same rule is still RED after 3 build cycles → stop guessing. Run `interrogate` on it, log it in `recipe-pls`, and ask the user (notify if they are away).
- **No arena work** (pure styling, docs, config): phases 1–2 are skipped and the cycle starts at build with the existing suite as the gate. Chief is the builder, so this exemption is logged as a `recipe-pls` row with ⚑. Work that changes what a user sees or can do (a `BH`) or an `NF` bar is never exempt: UI behavior goes through the arena like any rule.
- **Decision log.** Every phase transition, dispute, deferral and stuck rule is a `recipe-pls` row.

## Notify the user (mobile when Remote Control is connected)

Use the PushNotification tool: one line, under 200 characters, leading with what to act on. Notify only when they may have walked away:

| Event | When |
|---|---|
| Final gate green / feature done | at once |
| An artifact the user asked for is ready | at once, with its title |
| SEV1: production broken after a release | after the **1st** failed fix (immediately if a rollback also failed) |
| SEV2: deploy failed, old version serving | after **2** failed fix attempts |
| SEV3: CI red | after **3** failed fix attempts |
| Stuck rule, or a decision only the user can make | at once |

Never notify for routine progress. A "not sent" result means the user is watching; carry on.

## Skill routing

Route every kind of work through its skill: see `references/skill-protocols.md` (read it when the work changes kind).

## Keeping Co-Chief alive

- If waking it fails (restart, compaction), provision a new one and tell the user in one line.
- `/hydro-mode` called again in the same session: report the cycle state (phase, rule statuses, Co-Chief ID); never start a second Co-Chief.

## Stopping

"stop hydro" or "exit hydro" drops the Chief role and the cycle, and you say so.
