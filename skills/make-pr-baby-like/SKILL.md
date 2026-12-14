---
name: make-pr-baby-like
description: Make a pull request easy to review: tidy history, a why-first description, reviewer guidance. Never changes behavior.
---

# Make a PR easy to review

Adapted from poteto's pstack `make-pr-easy-to-review`. The goal is reviewability without behavior changes.

## Steps

1. Find the PR (URL or current branch). Inspect commits, diff size, changed paths, generated files and the description.
2. Name the reviewability problems: noisy commits, a stale description, unrelated changes, mechanical and logic changes mixed, missing tests, no clear entry point.
3. **Propose the plan before rewriting history or force-pushing.** Rewrite history only when the user asks or agrees.
4. Apply the safe improvements, then verify the tree still matches.

## History

Group commits in dependency order: schema or generated definitions → core logic → wiring → UI → tests. Before rewriting, record `ORIGINAL_TREE=$(git rev-parse origin/<head>^{tree})`; after, compare `git rev-parse HEAD^{tree}`. If the tree changed unintentionally, do not push.

## Description

A TL;DR that matches the actual diff; core files separated from generated or mechanical ones; risky behavior, migration order, rollout and test coverage called out; links to the issue or design doc. A reviewer reads it in under a minute: no SHA lists or metric tables. Write it with `technical-writing`.

## Guardrails

Never hide a behavior change inside "cleanup". Do not bypass hooks unless asked. A PR too big to fix with notes should be split, not polished.
