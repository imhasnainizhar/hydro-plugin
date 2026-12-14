---
description: Hooks, commands and the limits of the guarantees.
---

# Hooks and scripts

| Event | Script | Does |
|---|---|---|
| SessionStart | `hooks/restore-state.sh` | prints `.scico/state.md`, warns when files changed after the checkpoint |
| SessionStart, UserPromptSubmit, PostToolUse (Bash) | `scripts/scico_mode.py` | mode memory; per-prompt reminder; after compaction prints the banner, the ledger and `scico/index.md` |
| PreCompact | `hooks/snapshot-state.sh` | writes `.scico/snapshot.md` with mechanical facts |
| PreToolUse | `scripts/scico_arena.py guard` | blocks writes across the arena wall |
| PostToolUse, PostToolUseFailure | `scripts/scico_arena.py watch` | seals Co-Chief's files; reverts anyone else's changes to them |
| PreToolUse, PostToolUse, SessionStart | `scripts/scico_consensus.py` | the consensus PR gate and ballot recording |

## Commands

```bash
python3 <plugin>/scripts/scico_arena.py verify     # seal intact?
python3 <plugin>/scripts/scico_arena.py coverage   # every rule has tagged tests?
python3 <plugin>/scripts/scico_arena.py gate       # the final gate
python3 <plugin>/scripts/scico_consensus.py status # tally (Chief only)
```

Human-only, in your own terminal: `scico_arena.py seal`, `scico_consensus.py off`, `scico_consensus.py overrule <ballot>`.

## Limits

{% hint style="warning" %}
Scico guards against an agent trying to make tests pass, not an adversary running as the same user.
{% endhint %}

- The guard reads commands, so a program that writes files itself can slip past it; the watchdog checks file contents afterward and is the guarantee.
- Consensus gates any subagent's PR attempt while any session has it on, and checks local HEAD. Keep the branch you ship checked out.
- Repo files restored after compaction (ledger, `scico/index.md`) are text anyone with repo write access could edit; review changes to them like code.

Run the tests with `python3 -m unittest discover -s scripts`.
