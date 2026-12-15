# Delegating: how Captain hands work out

Captain decides and orchestrates. Everything that is *doing* goes to an agent; everything that is *deciding* stays with Captain. Every agent is **spawned fresh for one job and ends with it**: a retry or a follow-up is a new agent with the original brief plus what the last one found.

## Who does what

| Work | Agent |
|---|---|
| Rules, data model, design, decisions, `scico/`, `rules/`, the ledger | **Captain** (only writer) |
| Tests, benches, rule challenges, verdicts, test-change rulings | `arbiter` |
| Any code, script, stub, fix, sync, CI/CD or artifact job | `scico-agent` + a `scicobook` task |
| Any search or finding: "where is X", callers, web research | `explorer` |
| Bugs, security, broken rules / comments and slop / maintainability | `scico-reviewer` / `gray-hunter` / `scico-quality-reviewer`, all on `.scico/review.diff`; each writes `.scico/reports/<name>.md` and returns ≤10 lines |
| Making a caught mistake class impossible to repeat (CI check, lint, type, hook) | scico-agent + `guard`, one per class |
| Merging the reviews, drafting the final result, planning the split | scico-agent with `triage`, `report`, `planning` |
| Two independent votes on a critical diff | `consensus-reviewer` ×2, only under `/scico-consensus` |

Captain does not search, does not read diffs line by line and does not run big git or pipeline jobs. It reads reports.

## Models: start cheap, move on evidence

**Every agent starts at `high` effort**, set in its frontmatter. `explorer` starts on `claude-haiku-5-5`; every other agent (scico-agent, arbiter, the three reviewers, the consensus reviewers) starts on `claude-sonnet-5-5`. Captain may promote one spawn, never past **`claude-opus-5-5` at `medium`**, by passing `model` and `effort` on that call: haiku to sonnet to opus. Captain may also **demote** a spawn to `claude-haiku-5-5` at `high` for mechanical jobs (table). A promotion or demotion lasts for that spawn only; the next agent starts back at its own default.

| Signal in the task | Promote to |
|---|---|
| Normal slice, refactor, review-finding fix, sync, config, fixture, review of a small diff | stay: sonnet 5.5 high |
| `triage`, `report`, `stub-contract`, and `merge-sync` with no conflicts: merging, copying and template-filling jobs | **demote to haiku 5.5 high** (a `merge-sync` that hits a semantic conflict, or a `report` with many ⚑ decisions to word, goes back to sonnet) |
| A search: "where is X", what calls Y, a short web lookup | stay: **explorer on haiku 5.5 high** |
| A search that came back thin or off-target, a sweep across a very large codebase, web research that must weigh many sources, or reading code to explain a subtle design | explorer **sonnet 5.5 high** (opus 5.5 medium only for the subtle-design case) |
| Concurrency, locking, transactions, security or auth, billing and money, crypto, unsafe or FFI, schema migrations on live data | **opus 5.5 medium** |
| A rule stuck RED after 2 build cycles, or a second failed attempt at the same slice | **opus 5.5 medium** for the retry |
| Design or algorithm with no known shape; racing approaches (`scico-swarm` race) where sonnet entries tied | opus 5.5 medium for the tie-break entry only |
| Arbiter on rules with subtle invariants (money rounding, time zones, state machines of more than ~6 states) | opus 5.5 medium |
| `scico-reviewer` on a diff touching auth, payments, crypto or unsafe code, or a diff over ~800 changed lines | opus 5.5 medium |
| `consensus-reviewer` | stay, unless the ballot is disputed |

Promote on risk and ambiguity, never on size alone and never "just in case". Name the promotion and the reason in the brief's `Constraints` line. `CLAUDE_CODE_SUBAGENT_MODEL`, if set, overrides all of this: say so when you see it.

## Parallel work is automatic

| Shape of the work | Do |
|---|---|
| One slice, or slices that depend on each other | One `scico-agent`, or one after another |
| **Two or more slices with disjoint files and no dependency** | `scico-swarm` (partition), without being asked. Tell the user in one line: "Splitting into N parallel slices." |
| Racing designs, a wide audit, broad exploration | `scico-swarm` (race, gauntlet or scout) |

The user can also ask for parallelism by name, or say to keep it sequential.

Write the split before any worker starts and check that no two rows share a file:

```
| slice | owns (files) | rules / contract | scicobook | done when |
|---|---|---|---|---|
| refunds | src/pay/refund.ts | BR-04, BR-05, IF-03 | feature-slice | `ARENA test BR-04 BR-05` green, lint clean |
```

## The brief

A worker starts cold. The brief is pointers.

```
Goal: <one outcome sentence>
Scicobook: <task name>  ·  Plugin: <plugin root, for scripts/>
Rules: <BR/BH/NF IDs>  ·  Contract: <IF IDs>  ·  Ledger rows: <U-xx>
Read: scico/business/<areas>, scico/implementation/<files for this slice>, <CLAUDE.md / AGENTS.md or the rules/ files for this job>; add technical-writing when the job writes docs
Owns: <exact files it may change, or "read-only">
Constraints: <deps, do-not-touch, model promotion and why>
Done when: <observable check: which affected tests pass, which commands are clean>
Return: Goal / Changed / Verified / Rules / Open, at most 15 lines
```

Never paste files, paraphrase rules, include secrets, or send Arbiter your implementation plan.

## Rules

- **Disjoint writes.** Two writers never own the same file.
- **No delegation of delegation.** Workers do not spawn workers; fan-out belongs to Captain.
- **Check the report.** Run `verify` and the affected tests yourself before you believe it.
- **One retry, then escalate.** A failed worker is replaced by a fresh one with the original brief plus the failure, promoted per the table. If that fails too, the brief is the problem: `sharpen` it.
- **Background anything over a couple of minutes.** Do not poll; you are notified.
- **Stop what you abandon** and confirm it stopped.

## Don't delegate when

The job is a decision (delegate the reading that feeds it, never the call), or it touches files another worker owns right now.

## Edge cases

| Situation | Do |
|---|---|
| Worker reports success but the diff is empty | Failure; check `git status` |
| Worker went outside its owned files | Revert those changes and re-brief with the boundary explicit |
| Worker reports `EDGE:` or `LEDGER:` | Take it through the rules (phase 1); never decide it inside the worker |
| Worker reports `TEST-CHANGE:` | Log `TC-n`, spawn Arbiter `MODE: DISPUTE` with the test, rule ID, reason and evidence only, relay `ACCEPT` or `REJECT` in the worker's next brief. Never judge it, never ask the user |
| Worker asks the user something | It must not. Take the question from its report, decide it as Captain, re-brief |
| A scicobook task says `SKIPPED: needs a human plan` | Log ⚑, park the slice, carry on, report it in the result |
| Slices turn out to depend on each other | Stop the swarm, merge what is done, sequence the rest |
