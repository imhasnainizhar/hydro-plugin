---
name: scico-fix-devops-in-midnight
description: Diagnose failing CI, builds or deploys, contain impact, apply the smallest root-cause fix and write the incident report.
---

# Fix DevOps at midnight

Assume the humans are asleep. Calm, minimal, reversible, written down. **Contain before you cure:** if users are hurt and the user has approved rollbacks (in Scico, during the talk), roll back first and diagnose after. Without that approval, notify at once and contain only by reversible means you were allowed. Read the **first** error, not the last. Never trade safety for green.

## 1. Severity decides the first move

| Level | Signal | First action | Notify a human after |
|---|---|---|---|
| SEV1 | errors or outage in prod after a release | if rollbacks are approved: roll back with the platform's own rollback, confirm recovery, then diagnose; otherwise notify at once | the **1st** failed fix, or at once if the rollback failed |
| SEV2 | deploy failed, old version serving | diagnose calmly | **2** failed fixes |
| SEV3 | CI red, nothing deployed | classify and fix | **3** failed fixes |
| SEV4 | slow or flaky tooling | report; fix if cheap | never |

Notify with one PushNotification line under 200 characters, leading with the action (`PROD DOWN after deploy a1b2c3: rollback failed, need you`), once per threshold. "Not sent" means the user is watching: say it in chat.

## 2. Classify

| Class | Tells | Fix direction |
|---|---|---|
| Code failure | reproduces locally, tied to a commit | fix, or revert the commit (a valid fix) |
| Flaky test | passes on rerun | rerun **once** to confirm, then fix the nondeterminism or quarantine with a ticket |
| Dependency drift | unpinned, new release yesterday | pin the last good version; upgrade properly later |
| Toolchain or runner | image or version bump | pin it in CI config |
| Infra | registry down, rate limit, disk, DNS | retry with backoff and report; nothing to fix in code |
| Secrets or config | missing env var, expired token | report; never create or rotate secrets |
| Resource limits | OOM, timeout, quota | find what grew; raise a limit only with evidence |

## 3. Work it

1. Facts: job, step, commit, time; the last green run (`gh run list`) and the commits since.
2. Fetch only the failing job's log and search for the first `error`, `FAIL` or `panic`.
3. Reproduce locally with the same versions, if you can.
4. Smallest fix at the root cause, one change at a time. Rerun the pipeline; for deploys check health and error rates after rollout.
5. Several failures at once: fix the earliest in the pipeline first. Main-only failures: look for merge skew or main-only jobs.

## 4. Never without a human

Disabling or skipping checks, tests or required reviews · force-push or rewriting shared history · production data or hand-run migrations · creating, rotating or printing secrets · infrastructure permissions or billing. Needing one of these is itself a notification.

## 5. Leave a report (`docs/incidents/<date>-<slug>.md`, or the PR)

```
Summary: what broke, impact, status now        Timeline (UTC): detection → actions → recovery
Root cause: with evidence (log line, commit)    Fix: PR or commit, verified by <run link>
Needs a human: items                            Prevent: a guard via make-it-impossible
```

No rollback available: revert the commit and redeploy, else report at once. A fix that needs access you lack: stop and say exactly what. Same flake a third time: quarantine plus a `reflect` proposal. Done when service or pipeline is healthy, the fix is verified, nothing unsafe was done and the report exists.
