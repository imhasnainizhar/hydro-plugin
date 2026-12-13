---
name: make-pr-baby-like
description: Make a pull request trivially easy to review, with one purpose, small scope, commits ordered to tell the story, a why-first description, a review guide pointing at the risky spots, and proof it works. Includes splitting and stacking rules and a pre-open checklist. Use before opening a PR, when a PR is too big, or on "make this easy to review".
---

# Make PR Baby-Like

A reviewer's attention is the scarcest resource in the team. Spend it only on what needs judgment.

## Principles

1. **One purpose per PR.** A refactor, a feature and a formatting pass are three PRs.
2. **Small.** Aim for ≤ ~400 lines of real logic. Big changes become a stack.
3. **Why before what.** The reviewer needs the problem before the solution.
4. **Point at the risk.** Say where to look hard and where to skim.
5. **Proof included.** Commands run, results, and screenshots for UI.

## Split rules

Split out into separate PRs, earlier in the stack:
- pure renames and moves (mechanical, easy to approve)
- formatting or lint-only changes
- prep refactors that make the feature small
- dependency bumps
- generated code updates (separate commit at minimum)

Keep together: a behavior change and its tests, and a migration and the code that needs it, if they can't deploy separately.

## Commit order

Each commit builds and passes tests on its own, and tells one step:

1. prep refactor (no behavior change)
2. core change
3. callers updated
4. tests (or tests first, if it was TDD)
5. cleanup

Squash fixups ("wip", "fix typo", "address review") before review. Commit messages say why, in the imperative.

## Description template

```
## Why
<problem in one paragraph; link issue / BR IDs>

## What
- <approach in 3–5 bullets>

## Review guide
- Start at <file> — the heart of the change
- Skim (mechanical): <files>
- Look closely: <file:line> — <why it's risky>

## Verified
- <command> → <result>
- <screenshots / recording for UI>

## Not in this PR
- <deliberate follow-ups>

## Rollout / risk
- <migration order, feature flag, rollback>
```

## Pre-open checklist

- [ ] Diff self-reviewed as a stranger would read it
- [ ] `deslop` and `gray-hunter` on the diff; debug logs and stray files removed
- [ ] No unrelated changes (whitespace, drive-by edits)
- [ ] Tests for changed behavior, all green locally
- [ ] Secrets and local config not included
- [ ] Description written; `unslop` on it
- [ ] Title is the outcome: "Cap refunds at captured amount", not "refund changes"

## Edge cases

| Situation | Do |
|---|---|
| Can't split (tightly coupled) | Keep one PR, but order the commits and say "review commit by commit" |
| Huge generated diff | Separate commit, and tell the reviewer to skip it with the command that regenerates it |
| Urgent hotfix | Still why-first, but minimal; follow-up PR for cleanup |
| Reviewer asked for changes | New commits during review (easy re-review); squash only at merge if the repo does |
| Stack of PRs | Each PR states its position (2/4) and base; merge in order |

## Done when

A reviewer can understand the why in 30 seconds, knows where to focus, and can trust the proof.
