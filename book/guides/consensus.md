---
description: Two independent reviewers must approve before critical work ships.
---

# Consensus mode

For work where a mistake is expensive: **billing, auth, unsafe Rust**. Consensus extends Scico mode with phase 8: nothing ships until two independent reviewers approve the exact committed diff.

{% hint style="info" %}
Only **you** start it, by typing `/scico-consensus`. Claude can't load it itself.
{% endhint %}

## What it blocks

Until quorum: `gh pr create/merge/ready`, pull-request writes through `gh api` or GitHub MCP tools, and pushes to protected branches. Hooks enforce it for the main chat **and every subagent**.

## How it runs

1. **Turn on.** Chief runs `scico_consensus.py on --base <branch>` (add `--protect main,release` for more branches). The hook confirms `Scico consensus is ON`. If no confirmation appears, consensus is not enforced and Chief stops.
2. **Run the normal cycle** (phases 1 to 7). Consensus never skips them.
3. **Commit,** then rerun `gate` at that commit. A green gate is recorded for HEAD.
4. **Two fresh `consensus-reviewer` agents** are spawned in parallel, on different models when possible. Each gets only the base branch, the rules path and "review HEAD under `consensus-protocol`". No summary, no hints.
5. **Each reviewer works alone:** reads the diff, runs both review rubrics, checks the diff against `scico/business-rules.md` and the coding rules, then casts one ballot.

## Ballots

| | Meaning |
|---|---|
| `APPROVE` | no concrete failure scenario found; nits and questions go in the summary |
| `BLOCK` | a `path:line \| scenario` that leads to a wrong result, a security hole, broken data or a broken rule; or a `blocker` from the quality rubric |
| `RESOLVE` | a third fresh reviewer's `UPHOLD` or `OVERTURN` of a disputed BLOCK |

{% hint style="danger" %}
A ballot is tied to the head commit and diff hash. **Any new commit voids every vote**, even a one-line fix for a finding, because it is code nobody reviewed.
{% endhint %}

## Reading the result

| Result | Chief does |
|---|---|
| 2 approvals, no open block, gate green | ships what you asked for |
| a BLOCK Chief agrees with | fixes, commits, reruns the gate, two new reviewers |
| a BLOCK Chief disputes | one more fresh reviewer gets only the ballot id and finding |
| an upheld BLOCK still disputed | stops and tells you both sides; only you can `overrule` |
| a REJECTED ballot | reads the reason (stale diff, dirty tree, reviewer edited files), fixes the cause, spawns a fresh reviewer |

Findings from a BLOCK that touch a rule go through the edge path: rule change, Co-Chief test, then fix.

## Turning it off

Only you, in your own terminal: `scico_consensus.py off`. Otherwise it ends with the session. Another session on the same project is not gated, but any subagent's PR attempt is gated while any session has consensus on.

## Why reviewers are trustworthy

Fresh (no memory of building it), read-only (a reviewer that edits can't vote), blind (no tally, no other ballot), and bound to one diff. See [hooks and scripts](../reference/hooks-and-scripts.md) for the limits.
