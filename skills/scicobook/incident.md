# incident

Red CI, failed deploy or broken production. Load `scico-fix-devops-in-midnight` and follow it: severity, first move, the rollback rule, notifications and the incident report all live there.

Inside this task: anything that rule does not allow you (deleting data, changing production config, a rollback the user did not approve) → `SKIPPED: needs human approval`, and Captain sends the `EMERGENCY:` notification.
