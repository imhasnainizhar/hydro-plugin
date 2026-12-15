---
description: Consensus mode adds a second layer to Scico mode for security-critical work. Two independent reviewers must approve before anything ships.
---

# Consensus mode

Consensus mode is an **extension of [Scico mode](scico-mode.md)** for work where a mistake is expensive: billing, login and permissions, unsafe Rust. It adds one more step at the end: nothing ships until **two independent reviewers approve the exact same code**.

Use it on top of Scico mode, not instead of it. Everything in the normal cycle still happens first.

## Turn it on

Type this in Claude Code:

```
/scico-consensus
```

Only you can start it. Claude can't turn it on by itself. It lasts for the current session.

## What it blocks

Until two reviewers approve, Claude can't open, merge or mark ready a pull request, and can't push to protected branches. Hooks enforce this for the main chat **and every helper agent**, so there is no side door.

## How it works

```
 Normal Scico mode cycle, steps 1 to 6
              │
              ▼
 Commit the work, full suite runs on that commit
              │
              ▼
 7. CONSENSUS    Two fresh reviewers, each alone, each votes
              │
   ┌──────────┴──────────┐
   ▼                     ▼
 both APPROVE         someone BLOCKS
   │                     │
   ▼                     ▼
 can ship          fix it, commit, two new reviewers
```

1. **Normal cycle first.** Talk, tests, build, full suite, review and comments all run as usual.
2. **Commit.** The full suite runs again on that exact commit, because votes belong to a commit.
3. **Two fresh reviewers** start at the same time. They get almost nothing: the base branch, the rules, and "review this commit". No summary and no hints.
4. **Each reviews alone.** It reads the diff, checks it against the business rules, and casts one vote.

## The votes

| Vote | Meaning |
|---|---|
| `APPROVE` | Found no concrete way the code goes wrong. Small nits go in the summary. |
| `BLOCK` | Found a specific `file:line` and a scenario that leads to a wrong result, a security hole, broken data or a broken rule. |

A BLOCK can't be a hunch. It must name the place and describe how it fails.

## What Captain does with the result

| Result | What happens |
|---|---|
| 2 approvals, gate green | Shipping is allowed. Step 8 opens one PR from this commit (unless you said "no PR"); merging is still yours. |
| A BLOCK Captain agrees with | Captain has a scico-agent fix it; the full suite runs again on a new commit, and two new reviewers vote |
| A BLOCK Captain disagrees with | A third fresh reviewer judges that one finding |
| Still disputed after that | Captain stops and tells you both sides. Only you can overrule it. |

{% hint style="danger" %}
**Any new commit cancels every vote**, even a one-line fix. A fix is code nobody has reviewed yet, so the vote has to be redone.
{% endhint %}

## Why you can trust the vote

* **Fresh:** each reviewer is a new agent with no memory of building anything.
* **Read-only:** a reviewer that edits files can't vote.
* **Blind:** they can't see each other's votes or the running tally.
* **Tied to one commit:** a vote names the exact commit it reviewed.

## Turn it off

Only you can, in your own terminal, by running the plugin's `scico_consensus.py off`. Otherwise it ends with the session.
