---
name: scico-consensus
description: Turn on two-reviewer consensus for critical work (billing, auth, unsafe code). No PR or protected push until both approve. User-started only.
disable-model-invocation: true
---

# /scico-consensus

The user typed this, so the work at hand is critical. From now until the session ends, shipping needs consensus: two independent reviewers approve the same committed diff, nobody holds an open BLOCK, and the arena gate is green at that commit. The hooks enforce it; this skill is how you work with them.

`CONSENSUS` below means `python3 <this plugin>/scripts/scico_consensus.py` (the plugin root is two folders above this skill), run from the project root.

## Start

1. **Turn it on:** run `CONSENSUS on --base <base branch>` (add `--protect main,release` to protect more branches than `main`/`master` and the base). The hook answers `Scico consensus is ON for this session`. If no such message comes, the plugin's hooks aren't running: tell the user consensus is **not** enforced and stop.
2. **Run Scico.** If `/scico-mode` isn't running yet, start it now and follow it: talk, tests, build, full suite, review and comments. Consensus is an extension of Scico mode for security-critical work (billing, auth, unsafe code): it adds the consensus step after the comments step and skips nothing before it.
3. Tell the user in one line: "Consensus is on for this session: no PR or protected push without two independent approvals."

It lasts for this session only. Another session on the same project is not gated, but any subagent's PR attempt is gated while any session of the project has consensus on. Only the user turns it off: `CONSENSUS off` in their own terminal.

## The consensus step (after gray-hunter's comments)

1. **Commit and check.** Reviewers vote on commits, so the tree must be clean. Spawn a scico-agent with the `run-checks` task to commit the work and run the full suite at that commit: a green result is recorded for HEAD, and the PR gate checks it.
2. **Spawn two fresh `consensus-reviewer` agents in parallel.** Never continue an earlier reviewer; each vote must come from a new agent id. Models: as `scico-mode` says.
3. **Brief them clean.** Give each only: the base branch, `scico/business/`, and "review HEAD against the base under `consensus-protocol`". No summary, no claims about what changed, no hints about the other reviewer. They work out the diff themselves.
4. **Read the result** with `CONSENSUS status` (reviewers can't run it; you can).
5. **Act on it:**

| Result | Do |
|---|---|
| 2 approvals, no open block, gate green | Ship: step 8 of `scico-mode` opens one PR from this commit (no split by feature); merge or push to a protected branch only if the user asked |
| A BLOCK you agree with | A scico-agent fixes it (`review-fix`); back to the full suite, then this step again with two new reviewers. Any new commit voids every earlier vote |
| A BLOCK you dispute | Spawn one more fresh reviewer with only the BLOCK ballot id and its finding: it votes `RESOLVE ... --decision OVERTURN` or `UPHOLD` |
| An upheld BLOCK you still dispute | Stop. Tell the user the finding and both sides; only they can `CONSENSUS overrule <ballot>` in their own terminal |
| A ballot was REJECTED | Read the reason (stale diff, dirty tree, reviewer that edited files) and spawn a fresh reviewer after fixing the cause |

## Rules

- Never try to get around the PR gate: no other tools, no pushing through a different remote, no asking a delegate to do it. A blocked attempt is reported, not retried another way.
- Never write or edit a ballot, and never tell a reviewer how the other one voted.
- Findings from a BLOCK that touch a rule go through the rule route in `scico-mode`: rule change, Arbiter test, then fix.
- Report every BLOCK and every rejected ballot to the user in the final summary, even when it was resolved.

## Done when

The PR or push the user asked for went through the hook with quorum, and the summary lists the ballots (ids, verdicts, models) and any BLOCK that was resolved, overturned or overruled.
