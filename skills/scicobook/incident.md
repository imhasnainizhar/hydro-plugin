# incident

Red CI, failed deploy or broken production. Load `scico-fix-devops-in-midnight` and follow it; this is the triage frame.

| Severity | Signal | First move |
|---|---|---|
| SEV1 | production broken after a release | contain: roll back or disable the change, then diagnose |
| SEV2 | deploy failed, old version serving | read the first error in the failing job; no rollback needed |
| SEV3 | CI red, nothing deployed | first failing job, first error, smallest fix |

Always: find the **first** error, not the last; fix the root cause, not the check; no `--no-verify`, no disabling a test; write the incident report the skill describes. Rolling back, deleting data or changing production config beyond the brief → `SKIPPED: needs human approval`.
