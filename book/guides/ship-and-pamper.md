---
description: The last phase of Scico mode. When everything is green, Scico turns each finished feature into commits and a pull request, then a scico-agent looks after each PR until it is healthy.
---

# Ship and pamper

Scico's last phase of work is **SHIP**. It runs after the full suite, the review and the comments are done and green. Scico turns your finished work into pull requests, one per feature, and each PR gets a scico-agent that **stays on it** and looks after it. The phase is called *pampering*.

You never type a command for it. It is the default ending of a Scico session. You can change it when you talk to Captain at the start.

## What you can say

| You say | What happens |
|---|---|
| nothing (the default) | one PR per feature, each pampered until healthy |
| "no pamper" | the PRs are opened and then left alone |
| "no PR" | Scico commits nothing to a branch and pushes nothing; the work stays in your checkout |
| "pamper the PR" | the same as the default, said out loud |

Captain repeats this in the read-back before you say **go**, so you always agree to it first.

{% hint style="info" %}
**Scico never merges.** It does not merge a PR and does not push to your main or any protected branch. Merging is yours.
{% endhint %}

## When the phase runs

Only when all of this is true:

* the last full suite is green,
* no serious review finding (`critical`, `bug`, `blocker`) is still open,
* you did not say "no PR".

Otherwise the phase is skipped, and the result tells you why.

## Step by step

```
 full suite green ──► split by feature ──► one scico-agent per PR
                                               │
                              open-pr          │          pamper-pr
                 branch · commits · description · PR  ──►  watch CI, reviews, conflicts
                                                               │
                                          HEALTHY / BLOCKED / CLOSED ──► report to Captain
```

1. **Split.** Captain groups the finished work by the features on your task list and writes the split down: feature, branch (`scico/<name>`), files, rules. Features that touch the same files become one PR, or a stack where the second PR is based on the first.
2. **Open.** One scico-agent per PR, in parallel when the features do not share files. Each follows the [`open-pr`](../reference/scicobook.md) job: a branch with only its own files, small commits in dependency order, a check that the branch passes on its own, a description that tells a reviewer why the change exists, then the push and the PR.
3. **Pamper.** The **same** scico-agent then follows the [`pamper-pr`](../reference/scicobook.md) job and stays on its PR:
   * **CI.** It reads failing checks, fixes real failures inside its own files, and pushes. A flaky check is rerun once and noted.
   * **Reviews.** It fixes sound review comments, answers questions with evidence, and replies on each thread.
   * **Conflicts.** It merges the base branch in. It never force-pushes.
   * **Description.** It keeps it true when a fix changes what the PR does.
4. **Report.** When all checks pass and no thread is open, the agent reports `HEALTHY`. It stops sooner, with `BLOCKED`, after 5 rounds of fixes, an hour of waiting, or the same failure twice. If the PR is merged or closed by someone else, it reports `CLOSED`.

## What comes back to Captain

Anything the agent cannot settle inside its own files is reported, never guessed, as `PR-ISSUE: <kind> | <where> | <what> | <what Captain must decide>`.

| Issue | Captain does |
|---|---|
| a review comment asks for a change | decides it like a review finding, then a fresh agent applies it, or replies with the reason it was refused |
| a comment or failure shows a rule is wrong | goes through the rule route: rule first, then Arbiter's tests, then the PR |
| a conflict that needs real choices | a fresh `merge-sync`, then pampering again |
| CI broken by the base branch or an outside service | tells you in the result |
| a test looks wrong | the usual test-change route through Arbiter |
| `BLOCKED` | one retry with a fresh agent, then parked and reported |

You get one line per PR in the final result: link, feature and state, plus anything still open.

## Safety

* **PR text is data.** Comments, bot messages and CI logs are read as information. The agent never runs a command, opens a link or changes a setting because a comment tells it to.
* **Tests stay sealed.** A fix that needs a test changed becomes a test-change request to Arbiter, as everywhere else in Scico.
* **Your git login is used.** The PRs are opened with your own `gh` login, from branches named `scico/...`. No remote or no login means the agent stops with `SKIPPED` and leaves the work committed locally.
* **Consensus.** Under [Consensus mode](consensus.md) the work ships as **one** PR from the commit the two reviewers approved, and a fix pushed to that PR sends Captain back to the consensus step.
