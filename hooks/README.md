# Hooks

`hooks.json` is loaded automatically. Current hooks:

| Event | Script | Does |
|---|---|---|
| `SessionStart` (matcher `startup\|resume\|compact`) | `restore-state.sh` | Prints `.hydro/state.md` back into context. On a new or resumed session it also warns that saved agent IDs are stale |
| `PreToolUse` (matcher `Edit\|Write\|MultiEdit\|NotebookEdit\|Bash`) | `../scripts/hydro_arena.py guard` | Enforces the arena: only Co-Chief writes the `protected` globs in `.hydro/arena.json`, and Co-Chief writes nothing else. Blocks snapshot updates and `seal` from Chief's side. Exit 2 blocks with a message that says what to do instead |

## How the guard tells the sides apart

Claude Code puts `agent_type` in the hook input when a tool call comes from a subagent. The guard treats `agent_type` ending in `co-chief` (e.g. `hydro:co-chief`) as Co-Chief; the main chat and every other agent are Chief's side.

## Limits, and the backstop

The Bash check reads write targets from the command's words (`>`, `tee`, `sed -i`, `mv`, `cp`, `rm`, `git checkout --`, …). A program that writes files itself (`python -c`, a codegen script) is invisible to it. That is why Co-Chief seals its files after every write (`hydro_arena.py seal`), and `verify` and `gate` fail on any change since the seal. The hook is the early warning; the seal is the guarantee.

If the guard itself crashes, it exits 1 (non-blocking) and prints the error, so a bug in it never bricks a session; the seal still catches tampering.

Add scripts next to this file or in `../scripts/`, and reference them with `${CLAUDE_PLUGIN_ROOT}/...`.
