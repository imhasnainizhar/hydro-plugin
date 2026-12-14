---
name: scico-consensus
description: Turn on Scico consensus for this session - an extension of /scico-mode for critical work. From then on no pull request is opened, merged or marked ready, and nothing is pushed to a protected branch, until two independent consensus-reviewer agents approve the exact committed diff and the arena gate is green at that commit. Enforced by hooks; lasts until the session ends or the user turns it off in their own terminal. Only the user starts it, by typing /scico-consensus.
disable-model-invocation: true
---

# /scico-consensus

The user typed this, so the work at hand is critical. From now until the session ends, shipping needs consensus: two independent reviewers approve the same committed diff, nobody holds an open BLOCK, and the arena gate is green at that commit. The hooks enforce it; this skill is how you work with them.

`CONSENSUS` below means `python3 <this plugin>/scripts/scico_consensus.py` (the plugin root is two folders above this skill), run from the project root.

## Start

1. **Turn it on:** run `CONSENSUS on --base <base branch>` (add `--protect main,release` to protect more branches than `main`/`master` and the base). The hook answers `Scico consensus is ON for this session`. If no such message comes, the plugin's hooks aren't running: tell the user consensus is **not** enforced and stop.
2. **Run Scico.** If `/scico-mode` isn't running yet, start it now and follow it: rules, Co-Chief, tests, build by scico-agents, sync and review. Consensus is an extension of Scico mode for security-critical work (billing, auth, unsafe code): it adds phase 8 and never skips phases 1–7.
3. Tell the user in one line: "Consensus is on for this session: no PR or protected push without two independent approvals."

It lasts for this session only. Another session on the same project is not gated, but any subagent's PR attempt is gated while any session of the project has consensus on. Only the user turns it off: `CONSENSUS off` in their own terminal.

## Phase 8: CONSENSUS (after the final gate)

1. **Commit.** Reviewers vote on commits, so the tree must be clean. Run `ARENA gate` (the full one, with tests) at this commit: a green gate is recorded for HEAD, and the PR gate checks it.
2. **Spawn two fresh `consensus-reviewer` agents in parallel.** Never continue an earlier reviewer; each vote must come from a new agent id. Use different models when you can (for example, one on the strongest model and one on another), so they don't miss the same things.
3. **Brief them clean.** Give each only: the base branch, the rules file path, and "review HEAD against the base under `consensus-protocol`". No summary, no claims about what changed, no hints about the other reviewer. They work out the diff themselves.
4. **Read the result** with `CONSENSUS status` (reviewers can't run it; you can).
5. **Act on it:**

| Result | Do |
|---|---|
| 2 approvals, no open block, gate green | Ship: open the PR, merge or push as the user asked |
| A BLOCK you agree with | Fix it, commit, rerun the gate, and run phase 8 again with two new reviewers. Any new commit voids every earlier vote |
| A BLOCK you dispute | Spawn one more fresh reviewer with only the BLOCK ballot id and its finding: it votes `RESOLVE ... --decision OVERTURN` or `UPHOLD` |
| An upheld BLOCK you still dispute | Stop. Tell the user the finding and both sides; only they can `CONSENSUS overrule <ballot>` in their own terminal |
| A ballot was REJECTED | Read the reason (stale diff, dirty tree, reviewer that edited files) and spawn a fresh reviewer after fixing the cause |

## Rules

- Never try to get around the PR gate: no other tools, no pushing through a different remote, no asking a delegate to do it. A blocked attempt is reported, not retried another way.
- Never write or edit a ballot, and never tell a reviewer how the other one voted.
- Findings from a BLOCK that touch a rule go through the edge path (`scico-mode` step 6): rule change, Co-Chief test, then fix.
- Report every BLOCK and every rejected ballot to the user in the final summary, even when it was resolved.

## Done when

The PR or push the user asked for went through the hook with quorum, and the summary lists the ballots (ids, verdicts, models) and any BLOCK that was resolved, overturned or overruled.
