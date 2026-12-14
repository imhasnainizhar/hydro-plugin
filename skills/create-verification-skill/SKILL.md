---
name: create-verification-skill
description: Generate a project skill that drives the app like a user, so behavior is proven by running it.
---

# Create a verification skill

Output: `.claude/skills/verify-<app>/SKILL.md` in the user's project. **Every line in it has been run.** A step you did not execute does not ship, each step ends in something visible (text, exit code, response body, DB row), and reset is part of the skill.

## 1. Discover (then start the app; if it fails, fix or document the prerequisite)

| Find | Look in |
|---|---|
| app type, start command, ports, env | `package.json`, `Cargo.toml`, `Dockerfile`, Makefile, compose, `.env.example`, README |
| ready signal | health endpoint, log line, open port |
| seed and test data | seed scripts, fixtures, example-config test accounts |
| core flows | business rules (BR IDs), routes, CLI subcommands, README examples |
| external dependencies | local fakes or sandboxes for each |

## 2. Drive it the way its user would

| App | Drive with | Assert |
|---|---|---|
| Web UI | a browser tool: navigate, click by accessible name | visible text, never CSS |
| CLI | shell | exit code, stdout and stderr |
| HTTP or gRPC | `curl -sS -w '%{http_code}'`, `grpcurl`, `jq` | status and body fields |
| Worker or queue | enqueue a job | the side effect (row, file, call into a fake) |
| Library | a tiny script on the public API | its output |

## 3. Write the skill in this shape

```
---
name: verify-<app>
description: Start <app> and prove its core flows work by driving it like a user.
---
Prerequisites (tools, versions, env var names only) · Start (command, poll for ready with a timeout)
Reset · Journeys (3–6: steps → expected observable result, BR IDs covered) · Stop
Known issues · Verified (date, commit SHA)
```

Use test credentials from the project's seed or example config only; never real accounts or secret values. Take ports from config. Paid external APIs use the provider's test mode or a local fake, and the skill says which. Poll for readiness: `for i in $(seq 30); do curl -fs localhost:3000/health && break; sleep 1; done`.

## 4. Prove it

From a fresh shell run it top to bottom as written: start, reset, every journey, stop. Fix it until it passes **twice in a row**, then stamp date and SHA under Verified.

| Situation | Do |
|---|---|
| Needs cloud resources | local emulators, else a shared staging target and mark journeys `remote` |
| Start takes minutes | run in the background and document the time |
| SSO only | a dev-only login if the project allows, else ask |
| Mobile or desktop app | simulator or emulator CLI plus screenshots; document device and OS |
| Monorepo | one skill per app plus one for the cross-app journey |

Done when an agent with no context can follow it and prove the core flows in one pass. A scico-agent builds it.
