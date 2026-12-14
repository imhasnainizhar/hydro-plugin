---
name: scico-fix-devops-in-midnight
description: Diagnose failing CI, builds, deploys or post-release production problems, contain the impact first, apply the smallest safe root-cause fix, and leave an incident report for the engineers. Covers triage by blast radius, failure classes, safe and forbidden actions, and verification. Use when CI is red, a deploy failed, a pipeline broke, or production misbehaves after a release, at any hour.
---

# Scico: Fix DevOps at Midnight

Assume the humans are asleep. Be calm, minimal and reversible. Write everything down.

## Principles

1. **Contain before you cure.** If users are hurt, restore service first (rollback); diagnose afterward.
2. **Read the first error.** The last line of a log is usually fallout; the first failure is usually the cause.
3. **Smallest safe fix.** Change one thing, verify it, then move to the next.
4. **Never trade safety for green.** No disabled checks, skipped tests or force pushes.
5. **Leave a trail.** The engineers wake up to a report, not a mystery.

## Triage by blast radius

| Level | Signal | First action |
|---|---|---|
| **SEV1** users affected now | errors or outage in prod after a release | roll back via the platform's own rollback, confirm recovery, then diagnose |
| **SEV2** deploy failed, old version serving | failed deploy, prod healthy | diagnose calmly; nothing is on fire |
| **SEV3** CI red, nothing deployed | failing checks block merges | classify and fix |
| **SEV4** warning / degraded tooling | slow builds, flaky job | report, and fix if cheap |

## Classify the failure

| Class | Tells | Fix direction |
|---|---|---|
| Real code failure | reproduces locally, tied to a commit | fix the code, or revert the commit |
| Flaky test | passes on rerun, timing or order dependent | rerun **once** to confirm, then fix the nondeterminism or quarantine with a ticket |
| Dependency drift | unpinned version, new release yesterday | pin to the last good version, then upgrade properly later |
| Toolchain / runner | runner image changed, node/rust version bump | pin the version in CI config |
| Infra | registry down, rate limit, disk full, DNS | wait or retry with backoff; report; nothing to fix in code |
| Secrets / config | missing env var, expired token | report to humans; never create or rotate secrets yourself |
| Resource limits | OOM, timeout, quota | find what grew; raise the limit only with evidence |

## Procedure

1. **Facts:** which job, step, commit and time. Find the last green run (`gh run list`) and diff the commits since.
2. **First error:** fetch only the failing job's log and search for the first `error`/`FAIL`/`panic` (`scico-secure-context-from-monster`).
3. **Reproduce locally** with the same versions if you can.
4. **Fix** the root cause with the smallest change; a revert of the breaking commit is a valid fix.
5. **Verify:** rerun the pipeline; for deploys, check health and error rates after rollout.
6. **Report.**

## Forbidden without a human

- disabling or skipping checks, tests or required reviews
- force-pushing or rewriting shared history
- touching production data or running migrations by hand
- creating, rotating or printing secrets
- changing infrastructure permissions or billing

## Notify the human (mobile when Remote Control is connected)

Count your own failed fix attempts per incident. When the threshold is hit, send a PushNotification (one line, under 200 chars, lead with the action), then keep working on what is safe:

| Severity | Notify after | Example message |
|---|---|---|
| SEV1 | the **1st** failed fix, or at once if the rollback also failed | `PROD DOWN after deploy a1b2c3: rollback failed, need you` |
| SEV2 | **2** failed fixes | `Deploy failing at build step (2 fixes tried). Old version still serving` |
| SEV3 | **3** failed fixes | `CI red on main: auth tests, 3 fixes failed. Report in PR #42` |
| SEV4 | never; report only | — |
| Anything on the forbidden list needed | at once | `Need a human: expired deploy token for CI` |

Notify once per threshold, not per attempt. If the result says "not sent", the user is watching; tell them in chat instead.

## Report (`docs/incidents/<date>-<slug>.md` or the PR/issue)

```
Summary: <what broke, impact, status now>
Timeline (UTC): detection → actions → recovery
Root cause: <with evidence: log line, commit>
Fix: <PR/commit>; verified by <run link>
Needs a human: <items>
Prevent: <guard via make-it-impossible>
```

## Edge cases

| Situation | Do |
|---|---|
| Rollback not available | Revert the commit and redeploy; if that's impossible, page or report immediately |
| Fix needs a secret or access you lack | Stop, report exactly what's needed |
| Several failures at once | Fix the earliest in the pipeline first; later ones are often fallout |
| Failure only on main, not on PRs | Look for merge-skew or main-only jobs (deploy, release) |
| Same flake third time this week | Quarantine with a ticket plus a `reflect` proposal |

## Done when

Service is healthy or the pipeline green, the fix is verified, nothing unsafe was done, and the report is written.
