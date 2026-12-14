# Hooks

`hooks.json` is loaded automatically. Current hooks:

| Event | Script | Does |
|---|---|---|
| `SessionStart` (matcher `startup\|resume\|compact`) | `restore-state.sh` | Prints `.hydro/state.md` back into context. On a new or resumed session it also warns that saved agent IDs are stale. If any project file changed after `state.md` was written (for example, auto-compaction fired mid-task), it lists up to 5 of them and says to check git status and rerun tests before trusting the state | Also prints `.hydro/snapshot.md` when it is newer than `state.md`, or alone when no checkpoint exists |
| `PreCompact` | `snapshot-state.sh` | Before any compaction, writes `.hydro/snapshot.md` with mechanical facts only: time, state.md age, branch, HEAD, `git status`, diff size, last 5 commits. Runs only if `.hydro/` exists. Never touches `state.md`, never runs tests, never prints file contents |
| `PreToolUse` (every tool) | `../scripts/hydro_arena.py guard` | Takes the watchdog's trusted copy before the first tool ever runs. Enforces the arena: only Co-Chief writes the `protected` globs in `.hydro/arena.json`, and Co-Chief writes nothing else. Blocks snapshot updates and `seal` from Chief's side. Exit 2 blocks with a message that says what to do instead |
| `PreToolUse` (every tool) | `../scripts/hydro_consensus.py guard` | Only while `/hydro-consensus` is on for the session (any session, for subagents): blocks `gh pr create/merge/ready`, pull-request writes through `gh api` or GitHub MCP tools, and pushes to protected branches until two independent approvals, no open BLOCK and a green gate at HEAD. Always: only a `consensus-reviewer` votes, only the main chat turns it on, `off` and `overrule` are the human's |
| `PostToolUse` (every tool) | `../scripts/hydro_consensus.py watch` | Records `on` for the session, records each ballot with the caller's agent id (rejecting stale, dirty-tree or non-independent ones), and notes which agents wrote files |
| `SessionStart` | `../scripts/hydro_consensus.py session-start` | Says when consensus is on for the session, with the current tally |
| `PostToolUse`, `PostToolUseFailure` (every tool) | `../scripts/hydro_arena.py watch` | Seals Co-Chief's changes automatically; reverts any other change to Co-Chief's files from a trusted copy, reports it to the agent and logs it |

## How the guard tells the sides apart

Claude Code puts `agent_type` in the hook input when a tool call comes from a subagent. The guard treats `agent_type` ending in `co-chief` (e.g. `hydro:co-chief`) as Co-Chief; the main chat and every other agent are Chief's side.

## Two layers

| Layer | When | How it decides | What it does |
|---|---|---|---|
| `guard` (PreToolUse) | before every tool (checks Edit, Write, MultiEdit, NotebookEdit, Bash) | reads the path or the command's words | blocks the call with a message that says what to do instead |
| `watch` (PostToolUse, every tool) | after every tool call | compares file **contents** with a trusted copy | Co-Chief's call: seals its files (lock + trusted copy). Anyone else's: restores changed or deleted files, removes added ones, reports it, logs it |

The guard reads commands, so a program that writes files itself (`python -c`, a codegen script, an MCP tool) can get past it. The watchdog doesn't read commands at all: it checks the files after the fact, so how they were changed doesn't matter. The guard is the early warning; the watchdog is the guarantee.

The trusted copy lives outside the project, in `~/.cache/hydro-arena/` (or `$XDG_CACHE_HOME`, or `$HYDRO_ARENA_STORE`), keyed by project path. The folder must be private (mode 700, owned by you, not a link) or the watchdog refuses to use it. The guard blocks Chief's side from naming or editing it, and a manifest entry can never point outside the project. The watchdog reads the protected globs from that copy of `arena.json`, so editing the project's `arena.json` cannot shrink what is watched. If the trusted copy is missing (first run, or the cache was cleared), the check trusts the project only if `.hydro/arena.lock` matches. Otherwise it adopts nothing and reports it on every call until Co-Chief seals again.

While a Co-Chief tool call is in flight, a parallel check from Chief's side waits instead of reverting (up to 5 minutes), so Co-Chief's own edits are never undone. Co-Chief's call vouches only for what it touched: an Edit or Write for its one file, a Read or search for nothing, and any other watched file that drifted is put back before sealing. A Co-Chief Bash call may write invisibly (a runner updating snapshots, a generator), so it is accepted whole, unless a Chief-side call ran during it; then only the files the command visibly writes are kept. A symlink at a protected path never matches a sealed file and is replaced. A damaged trusted copy, or a missing one after it once existed, is treated as tampering: nothing is adopted until Co-Chief seals again. If the watchdog itself fails, it tells the agent the arena is unverified instead of staying silent.

Paths are resolved through symlinks and `..` before matching, so a link into a Co-Chief file is treated as that file.

## The human override

The hooks stop Claude, not you. To change a Co-Chief test yourself, edit it, then run `hydro_arena.py seal` in your own terminal and type `SEAL`: it rewrites `.hydro/arena.lock` and the watchdog's trusted copy from the files as they are. It refuses without an interactive terminal or inside a Claude Code session, the guard also blocks any command naming both `hydro` and `seal`, and `gate` lists every human seal so you can confirm each was you. Without it, the watchdog restores your edit on Claude's next tool call.

## Threat model

Hydro guards against an agent under pressure to make tests pass, not against an adversary. Chief and Co-Chief run as the same user, so a program written specifically to rewrite the trusted copy, or to fake the "Co-Chief is mid-edit" marker, could still succeed. Signing them would not help, since the key would sit where Chief can read it; no same-user mechanism can rule that out. Doing it would take a deliberate attack on Hydro's own files, every revert is logged outside the project, and git history shows who changed what.

Consensus has the same limit, plus two of its own. Claude Code's docs don't say whether a subagent's hook input carries its parent's `session_id`, so any subagent's PR attempt is gated while *any* session of the project has consensus on. That's stricter, and it also gates subagents of a parallel session on the same project. And the gate checks local HEAD: a `gh pr merge` of a remote branch that differs from HEAD is judged by HEAD's ballots. Keep the branch you ship checked out.

If the guard itself crashes, it exits 1 (non-blocking) and prints the error, so a bug in it never bricks a session; the watchdog and `gate` still catch tampering. The watchdog instead reports its failure to the agent (exit 2; the tool has already run, so the message tells it to treat the arena as unverified).

Add scripts next to this file or in `../scripts/`, and reference them with `${CLAUDE_PLUGIN_ROOT}/...`.
