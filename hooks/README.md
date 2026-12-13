# Hooks

`hooks.json` is loaded automatically. Current hooks:

| Event | Script | Does |
|---|---|---|
| `SessionStart` (matcher `startup\|resume\|compact`) | `restore-state.sh` | Prints `.hydro/state.md` back into context. On a new or resumed session it also warns that saved agent IDs are stale. If any project file changed after `state.md` was written (for example, auto-compaction fired mid-task), it lists up to 5 of them and says to check git status and rerun tests before trusting the state | Also prints `.hydro/snapshot.md` when it is newer than `state.md`, or alone when no checkpoint exists |
| `PreCompact` | `snapshot-state.sh` | Before any compaction, writes `.hydro/snapshot.md` with mechanical facts only: time, state.md age, branch, HEAD, `git status`, diff size, last 5 commits. Runs only if `.hydro/` exists. Never touches `state.md`, never runs tests, never prints file contents |
| `PreToolUse` (matcher `Edit\|Write\|MultiEdit\|NotebookEdit\|Bash`) | `../scripts/hydro_arena.py guard` | Enforces the arena: only Co-Chief writes the `protected` globs in `.hydro/arena.json`, and Co-Chief writes nothing else. Blocks snapshot updates and `seal` from Chief's side. Exit 2 blocks with a message that says what to do instead |

## How the guard tells the sides apart

Claude Code puts `agent_type` in the hook input when a tool call comes from a subagent. The guard treats `agent_type` ending in `co-chief` (e.g. `hydro:co-chief`) as Co-Chief; the main chat and every other agent are Chief's side.

## Limits, and the backstop

The Bash check reads write targets from the command's words (`>`, `tee`, `sed -i`, `mv`, `cp`, `rm`, `git checkout --`, …). A program that writes files itself (`python -c`, a codegen script) is invisible to it. That is why Co-Chief seals its files after every write (`hydro_arena.py seal`), and `verify` and `gate` fail on any change since the seal. The hook is the early warning; the seal is the guarantee.

Paths are resolved through symlinks and `..` before matching, so a link into a Co-Chief file is treated as that file. Chief's side may not mention `.hydro/arena.lock` in a non-read command or run anything that names both `hydro_arena` and `seal`.

**Threat model.** The guard is built for an honest agent under pressure to make tests pass, not for an adversary. Any program that can run arbitrary code can, in the end, rewrite files the hook cannot see. The last line of defense is the diff: Co-Chief's files and `.hydro/arena.lock` changing in a commit that Co-Chief did not make is visible in git history and in review.

If the guard itself crashes, it exits 1 (non-blocking) and prints the error, so a bug in it never bricks a session; the seal still catches tampering.

Add scripts next to this file or in `../scripts/`, and reference them with `${CLAUDE_PLUGIN_ROOT}/...`.
