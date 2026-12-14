---
name: maintain-verification-skill
description: Recheck the project's verify skill against current code and fix drift without hiding real app bugs.
---

# Maintain a verification skill

A verify skill that lies is worse than none. Run it as written **before** changing anything, and never bend it to hide a broken app. At most one PR per pass: proven corrections plus up to two new journeys.

```
find verify-* skills → note their Verified SHA → git log <sha>..HEAD (routes, CLI, config, ports, seeds)
 → run top to bottom in a fresh shell, PASS or FAIL per step → triage every FAIL → fix drift, run each fix
 → compare journeys with current rules and flows, add ≤ 2 for the biggest gaps, run them
 → update Verified (date, SHA) → one PR, or "verified, no changes"
```

## Triage every FAIL

| Symptom | It is | Do |
|---|---|---|
| command not found, script renamed, port or URL moved, label changed with the same behavior, flow redesigned | **drift** | take the correct step from current code, run it, confirm it passes |
| 500, crash, wrong data, behavior against a business rule | **app bug** | report with a repro and the BR ID; leave the skill alone |
| passes sometimes | flaky | run 3×, then document it or fix the wait; never retry silently |
| DB down, no Docker | environment | report the prerequisite |

Cannot tell drift from bug: treat it as a bug and ask. A false bug report is cheaper than a hidden one. Drift and a bug in one journey: fix the drift, report the bug, and the journey stays red until the app is fixed. A removed flow removes its journey, citing the commit. No verify skill yet: `create-verification-skill`.

## PR body

```
Why: verify-<app> drifted since <sha>: N steps failing from skill drift.
Changes: journey "checkout": "Pay" → "Place order" (UI copy change in abc123)
App bugs found, not fixed here: POST /refunds 500 on amount=0 (BR-04), repro: …
Verified: full run PASS ×2 at <sha>
```

Done when every step was run, every FAIL is classified, corrections are proven, bugs are reported and not masked, and the stamp is current.
