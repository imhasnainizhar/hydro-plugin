# ci-cd

Write or repair a pipeline. The pipeline is code: small, versioned, runnable locally where possible.

1. Read the coding rules' CI checks list and the existing workflow files. The pipeline must run exactly those checks.
2. Make each job do one thing: install, check, test, build. Fail fast; cache dependencies; pin versions and action SHAs.
3. Secrets come from the CI secret store by name. **Never write a value.** A job that needs a secret that does not exist → `SKIPPED: needs secret <NAME>`.
4. Test the workflow locally (`act`, the script it calls, or a dry run). Lint the YAML.
5. No deploy or publish step that runs on a branch push unless the brief says so. Production deploys need an environment with an approval gate.
6. Report: the jobs, what each runs, how you verified, what only CI can verify.
