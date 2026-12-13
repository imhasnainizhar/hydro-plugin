---
name: create-verification-skill
description: Generate a project-local skill that drives the app like a real user (web UI, CLI, HTTP service, worker or library), so behavior is proven by running it, not assumed. Discovers how to start, seed, drive and stop the app, writes copy-pasteable journeys with observable expected results, and proves every step by running it. Use when a project has no reliable end-to-end check, or on "make a verify skill".
---

# Create Verification Skill

Output: `.claude/skills/verify-<app>/SKILL.md` in the user's project. Every line in it has been run.

## Principles

1. **Run, don't read.** Every command in the skill is executed during creation. Unrun steps don't ship.
2. **Observable results.** Each step ends in something visible: text on screen, an exit code, a response body or a DB row.
3. **User's-eye view.** Journeys follow what a user does, not internal function calls.
4. **Reset is part of the skill.** A check that only works on a fresh machine isn't one.

## Discover

| Question | Where to look |
|---|---|
| App type | package.json, Cargo.toml, Dockerfile, framework config |
| Start command, ports, env | scripts, Makefile, docker-compose, `.env.example`, README |
| Readiness signal | health endpoint, log line, open port |
| Seed and test data | seed scripts, fixtures, factories, `.env.example` test accounts |
| Core flows | business rules (BR IDs), routes, CLI subcommands, README examples |
| External deps | DB, queue, third-party APIs; are there local fakes or sandboxes? |

Run the start command. If it fails, fix the environment or document the prerequisite, then run it again.

## Driving by app type

- **Web UI:** a browser tool (navigate, click by accessible name, read page text, screenshot). Assert on visible text, not CSS.
- **CLI:** shell commands; assert exit codes and stdout/stderr content.
- **HTTP/gRPC:** `curl -sS -w '%{http_code}'` or `grpcurl`; assert status and body fields with `jq`.
- **Worker/queue:** enqueue a job, then assert the side effect (DB row, file, outbound call in a fake).
- **Library:** a tiny script importing the public API; assert its output.

## Skill structure

```
---
name: verify-<app>
description: Start <app> and prove its core flows work by driving it like a user.
---
## Prerequisites   (tools, versions, env vars by name only)
## Start           (command; wait-for-ready loop with timeout)
## Reset           (how to return to clean state)
## Journeys        (3–6, each: steps → expected observable result, BR IDs covered)
## Stop
## Known issues    (flaky steps, slow starts, and how to handle them)
## Verified        (date, commit SHA)
```

## Specialized rules

- Use test credentials from the project's seed or example config only; never real accounts, and never secret values written into the skill.
- Wait-for-ready loops poll with a timeout (`for i in $(seq 30); do curl -fs localhost:3000/health && break; sleep 1; done`).
- Pick ports from config, never hard-code guesses.
- External paid APIs: use the provider's test mode or a local fake; document which.
- Each journey cites the business rules it exercises.

## Prove it

From a fresh shell, run the whole skill top to bottom exactly as written: start → reset → every journey → stop. Fix the skill until it all passes twice in a row. Record the date and commit SHA under **Verified**.

## Edge cases

| Situation | Do |
|---|---|
| App needs cloud resources | Prefer local emulators; else document a shared staging target and mark journeys `remote` |
| Start takes minutes | Run it in the background; document the expected time |
| Auth with SSO only | Add a dev-only login path if the project allows; otherwise ask the user |
| Mobile/desktop app | Use the simulator or emulator CLI and screenshots; document device and OS |
| Monorepo, several apps | One verify skill per app, plus one for the cross-app journey |

## Done when

A new agent with no context can follow the skill and prove the core flows in one pass.
