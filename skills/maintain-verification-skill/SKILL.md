---
name: maintain-verification-skill
description: Periodically recheck the project's verify skill against current code, run every step, tell skill drift from real app bugs, prove corrections by running them, and propose at most one PR of proven fixes plus at most two new journeys. Use on a schedule, after large changes, or when verification steps start failing.
---

# Maintain Verification Skill

A verify skill that lies is worse than none. Keep it true, and never bend it to hide a broken app.

## Principles

1. **Run everything as written first.** That is the baseline before you change anything.
2. **Drift vs bug.** A failing step is either the skill being stale or the app being broken. Never "fix" the skill to hide a bug.
3. **Only proven corrections ship.** Each change is run and passes before it goes into the PR.
4. **Small PR.** At most one PR per pass, with corrections plus up to two new journeys.

## Procedure

1. Find the project's `verify-*` skill(s) and note their **Verified** commit.
2. `git log --oneline <verified-sha>..HEAD`: what changed since then, focusing on routes, CLI, config, ports and seeds.
3. Run the skill top to bottom in a fresh shell. Record each step as PASS or FAIL with its output.
4. Triage each FAIL (table below).
5. For each skill drift: find the correct step from current code, run it, and confirm it passes.
6. Coverage: compare the journeys with the current business rules and core flows. Add at most 2 journeys for the most important uncovered flows, and run them.
7. Update **Verified** (date and SHA). Open one PR, or report "verified, no changes".

## Triage

| Symptom | Likely | Action |
|---|---|---|
| Command not found / script renamed | drift | Update the command from package scripts or the Makefile |
| Port or URL changed | drift | Read it from config |
| UI text or label changed, same behavior | drift | Update the selector or text |
| Flow redesigned (new step) | drift | Rewrite the journey from the new flow |
| 500 error, crash, wrong data | **app bug** | Report it with a repro; leave the skill unchanged |
| Behavior contradicts a business rule | **app bug** | Report with the BR ID |
| Passes sometimes | flaky | Run 3×, then document it or fix the wait logic; never just retry silently |
| Env missing (DB down, no Docker) | environment | Report the prerequisite; nothing to fix in the skill or app |

## PR contents

```
## Why
verify-<app> drifted since <sha>: N steps failing from skill drift.
## Changes
- Journey "checkout": button label "Pay" → "Place order" (UI copy change in abc123)
## App bugs found (not fixed here)
- POST /refunds 500 on amount=0 (BR-04) — repro: ...
## Verified
Full run PASS ×2 at <sha>
```

## Edge cases

| Situation | Do |
|---|---|
| Everything passes, no coverage gaps | Change nothing; report "verified at <sha>" |
| Skill drift *and* app bug in the same journey | Fix the drift, then report the bug; the journey stays failing until the app is fixed |
| Journey's flow removed from the product | Remove the journey, cite the commit |
| Can't tell drift from bug | Treat it as a bug and ask; a false bug report is cheaper than a hidden one |
| No verify skill exists | Run `create-verification-skill` instead |

## Done when

Every step was run, each FAIL is classified, the corrections are proven, app bugs are reported and not masked, and the Verified stamp is current.
