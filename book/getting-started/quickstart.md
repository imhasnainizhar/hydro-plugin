---
description: Run /scico-mode and see what happens, step by step.
---

# Quickstart

```
/scico-mode I want a discount coupon feature for my shop
```

What happens, in order:

1. The main chat becomes **Chief**. It reads the arena rules and checks who owns your coding rules (`CLAUDE.md`, `AGENTS.md`, or neither).
2. **Co-Chief** is started once in the background. It reads your test setup and waits on standby.
3. In the **same reply**, Chief asks the first short round of business-rule questions, each with a proposed default.
4. You answer. Chief writes each rule into the ledger and into `scico/business-rules.md`.
5. When a batch of rules is accepted, Co-Chief writes failing tests. Then scico-agents build until they pass.
6. The branch is synced with upstream, reviewers run, findings are fixed, and the final gate runs.
7. You get a summary and, with Remote Control, a push notification.

## Things you can say any time

| Say | Effect |
|---|---|
| a new rule, in any wording | Chief records it verbatim before replying |
| "skip the quality review" | the optional quality reviewer is skipped (logged) |
| "swarm this" / "do it in parallel" | forces parallel scico-agents |
| `/scico-consensus` | adds the two-reviewer gate for critical work |
| `/scico-mode` again | reports the cycle state; never starts a second Co-Chief |
| "stop scico" | leaves the cycle; the ledger and folders stay |
