---
description: The hooks that stop builders from editing, skipping or weakening tests.
---

# The arena: why tests can't be bent

The only thing that makes "tests pass" meaningful is that the builders can't touch the tests. Scico enforces that with hooks.

| Layer | When | What |
|---|---|---|
| `.scico/arena.json` | written by Co-Chief at PROVISION | the rules file, the `protected` globs (tests, fixtures, runner config, snapshots) and the test command |
| `guard` (PreToolUse) | before each tool | blocks Chief's side from writing protected paths, updating snapshots or sealing; blocks Co-Chief from writing outside its files |
| `watch` (PostToolUse) | after every tool | seals Co-Chief's changes; reverts any other change to protected files from a trusted copy outside the project, however it was made |
| `verify` | at each verdict | lists any protected file that differs from the seal |
| `coverage` | before build and at the gate | every active rule has a tagged test; every `BR` has happy, boundary and forbidden tests |
| `gate` | phase 7 | seal intact, coverage, rule statuses, no blocking findings, the full suite passes |

## Disputes

If Chief thinks a test is wrong, it sends `MODE: DISPUTE` citing the rule. Co-Chief changes the test only if the **rule text** supports Chief. "The code doesn't do that" is never a reason.

## Changing a test yourself

You can always edit a test. Then, in your own terminal (Claude's side is blocked from this):

```bash
python3 "$(find ~/.claude/plugins -name scico_arena.py | head -n 1)" seal
```

Type `SEAL` when asked. The final gate lists every human seal.

{% hint style="warning" %}
Without a seal, the watchdog puts your edit back on Claude's next tool call.
{% endhint %}

## Limits

Scico guards against an agent under pressure to turn tests green, not against a determined adversary running as the same user. See [hooks and scripts](../reference/hooks-and-scripts.md).
