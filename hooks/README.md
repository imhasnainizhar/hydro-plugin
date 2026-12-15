# Hooks

`hooks.json` is loaded automatically. Current hooks:

| Event | Script | Does |
|---|---|---|
| `SessionStart` (first, same matcher) | `skill-index.sh` | Prints `skills/INDEX.md`, the skills in order of importance (`scico-mode` on top), because Claude Code lists plugin skills alphabetically. `scripts/test_skill_index.py` fails if a skill is missing from the index |
| `SessionStart` (matcher `startup\|resume\|compact`) | `restore-state.sh` | Prints `.scico/state.md` back into context. On a new or resumed session it also says agent IDs are stale and never reused (every agent is spawned fresh). If any project file changed after `state.md` was written (for example, auto-compaction fired mid-task), it lists up to 5 of them and says to check git status and rerun tests before trusting the state | Also prints `.scico/snapshot.md` when it is newer than `state.md`, or alone when no checkpoint exists |
| `SessionStart` (first), `UserPromptSubmit`, `PostToolUse` (Bash) | `../scripts/scico_mode.py session-start`, `prompt`, `watch` | Mode memory. A prompt starting with `/scico-mode` (or Captain's `scico_mode.py on`, recorded by `watch` for the main chat only) marks the session on in `.scico/mode.json`, creates `.scico/rules.md` if missing, and `stop scico` marks it off. While on, every prompt gets a one-line reminder (you are Captain, record any rule in the ledger first). After compaction or resume of an on-session, `session-start` prints the mode banner, the ledger (up to 200 lines) and `scico/index.md` (up to 40 lines) when it exists. A new session of the project is told the mode was on before, never switched on. Entries older than 30 days are pruned. Never blocks: on error it exits 1 |
| `PreCompact` | `snapshot-state.sh` | Before any compaction, writes `.scico/snapshot.md` with mechanical facts only: time, state.md age, branch, HEAD, `git status`, diff size, last 5 commits. Runs only if `.scico/` exists. Never touches `state.md`, never runs tests, never prints file contents |
| `PreToolUse` (every tool) | `../scripts/scico_mode.py guard` | Captain's boundary, only for the main chat of a session in Scico mode (subagents are never touched). Bash: only `scico_mode.py on|off` and `scico_consensus.py on|status`, with no pipes, `;`, `&&` or redirects. Read, Grep, Glob, Write, Edit: only under `.scico/`, `scico/`, `rules/` (Read also the plugin's `skills/`; Write also `~/.claude/`). WebSearch, WebFetch: refused. Spawning an `opus` or `fable` agent is refused unless the brief says `COMPLEX: <why>`. Exit 2 with a message that says to hand the whole subtask to one scico-agent or one `explorer` question. A broken hook exits 1 and never blocks |
| `PreToolUse` (every tool) | `../scripts/scico_arena.py guard` | Takes the watchdog's trusted copy before the first tool ever runs. Enforces the arena: only Arbiter writes the `protected` globs in `.scico/arena.json`, and Arbiter writes nothing else. Blocks snapshot updates and `seal` from Captain's side. Exit 2 blocks with a message that says what to do instead |
| `PreToolUse` (every tool) | `../scripts/scico_consensus.py guard` | Only while `/scico-consensus` is on for the session (any session, for subagents): blocks `gh pr create/merge/ready`, pull-request writes through `gh api` or GitHub MCP tools, and pushes to protected branches until two independent approvals, no open BLOCK and a green gate at HEAD. Always: only a `consensus-reviewer` votes, only the main chat turns it on, `off` and `overrule` are the human's |
| `PostToolUse` (every tool) | `../scripts/scico_consensus.py watch` | Records `on` for the session, records each ballot with the caller's agent id (rejecting stale, dirty-tree or non-independent ones), and notes which agents wrote files |
| `SessionStart` | `../scripts/scico_consensus.py session-start` | Says when consensus is on for the session, with the current tally |
| `PostToolUse`, `PostToolUseFailure` (every tool) | `../scripts/scico_arena.py watch` | Seals Arbiter's changes automatically; reverts any other change to Arbiter's files from a trusted copy, reports it to the agent and logs it |
| `PostToolUse` (Write, Edit, MultiEdit) | `../scripts/scico_docs.py hook` | After a write under `scico/` (not a generated file), regenerates `business/index.md`, `decisions/index.md` and `trace.md`, then reports any layer problem to the agent. Never blocks |

## How the guard tells the sides apart

Claude Code puts `agent_type` in the hook input when a tool call comes from a subagent. The guard treats `agent_type` ending in `arbiter` (e.g. `scico:arbiter`) as Arbiter; the main chat and every other agent are Captain's side.

## Two layers

| Layer | When | How it decides | What it does |
|---|---|---|---|
| `guard` (PreToolUse) | before every tool (checks Edit, Write, MultiEdit, NotebookEdit, Bash) | reads the path or the command's words | blocks the call with a message that says what to do instead |
| `watch` (PostToolUse, every tool) | after every tool call | compares file **contents** with a trusted copy | Arbiter's call: seals its files (lock + trusted copy). Anyone else's: restores changed or deleted files, removes added ones, reports it, logs it |

The guard reads commands, so a program that writes files itself (`python -c`, a codegen script, an MCP tool) can get past it. The watchdog doesn't read commands at all: it checks the files after the fact, so how they were changed doesn't matter. The guard is the early warning; the watchdog is the guarantee.

The trusted copy lives outside the project, in `~/.cache/scico-arena/` (or `$XDG_CACHE_HOME`, or `$SCICO_ARENA_STORE`), keyed by project path. The folder must be private (mode 700, owned by you, not a link) or the watchdog refuses to use it. The guard blocks Captain's side from naming or editing it, and a manifest entry can never point outside the project. The watchdog reads the protected globs from that copy of `arena.json`, so editing the project's `arena.json` cannot shrink what is watched. If the trusted copy is missing (first run, or the cache was cleared), the check trusts the project only if `.scico/arena.lock` matches. Otherwise it adopts nothing and reports it on every call until Arbiter seals again.

While an Arbiter tool call is in flight, a parallel check from Captain's side waits instead of reverting (up to 5 minutes), so Arbiter's own edits are never undone. Arbiter's call vouches only for what it touched: an Edit or Write for its one file, a Read or search for nothing, and any other watched file that drifted is put back before sealing. An Arbiter Bash call may write invisibly (a runner updating snapshots, a generator), so it is accepted whole, unless a Captain-side call ran during it; then only the files the command visibly writes are kept. A symlink at a protected path never matches a sealed file and is replaced. A damaged trusted copy, or a missing one after it once existed, is treated as tampering: nothing is adopted until Arbiter seals again. If the watchdog itself fails, it tells the agent the arena is unverified instead of staying silent.

Paths are resolved through symlinks and `..` before matching, so a link into an Arbiter file is treated as that file.

## The phase marker: other hooks stand down while tests are red

Test-first work is red on purpose. A project hook that fails a Stop or a lint check while tests fail (for example a project's own `Stop` hook or `check-edited.sh`) then burns turns on failures that are expected. `scico_arena.py` writes `.scico/phase`:

| Value | Written when |
|---|---|
| `RED` | Arbiter writes or edits a test; an affected run (`scico_arena.py test <IDs>`) fails; `gate` fails on the suite |
| `GREEN` | an affected run passes; `gate` is green |
| *(no file)* | Scico is not in use here |

Make the other hook honor it with one line at the top:

```sh
[ "$(cat "${CLAUDE_PROJECT_DIR:-.}/.scico/phase" 2>/dev/null)" = RED ] && exit 0
```

`scico_arena.py phase` prints the same value. The marker only silences checks that would fail because tests are red; the final `gate` still runs everything.

## The human override

The hooks stop Claude, not you. To change an Arbiter test yourself, edit it, then run `scico_arena.py seal` in your own terminal and type `SEAL`: it rewrites `.scico/arena.lock` and the watchdog's trusted copy from the files as they are. It refuses without an interactive terminal or inside a Claude Code session, the guard also blocks any command naming both `scico` and `seal`, and `gate` lists every human seal so you can confirm each was you. Without it, the watchdog restores your edit on Claude's next tool call.

## Threat model

Scico guards against an agent under pressure to make tests pass, not against an adversary. Captain and Arbiter run as the same user, so a program written specifically to rewrite the trusted copy, or to fake the "Arbiter is mid-edit" marker, could still succeed. Signing them would not help, since the key would sit where Captain can read it; no same-user mechanism can rule that out. Doing it would take a deliberate attack on Scico's own files, every revert is logged outside the project, and git history shows who changed what.

Consensus has the same limit, plus two of its own. Claude Code's docs don't say whether a subagent's hook input carries its parent's `session_id`, so any subagent's PR attempt is gated while *any* session of the project has consensus on. That's stricter, and it also gates subagents of a parallel session on the same project. And the gate checks local HEAD: a `gh pr merge` of a remote branch that differs from HEAD is judged by HEAD's ballots. Keep the branch you ship checked out. The consensus store is kept out of agents' reach by matching its path and by refusing scripts that import `scico_consensus` or `scico_arena`; a program written to find and rewrite it directly could still do so, as with the arena's trusted copy. Reviewers are locked to reading: git commands that change state and background runs are refused, a Bash call that leaves no snapshot counts as an edit, and a vote is rejected if HEAD moved since the reviewer started.

If the guard itself crashes, it exits 1 (non-blocking) and prints the error, so a bug in it never bricks a session; the watchdog and `gate` still catch tampering. The watchdog instead reports its failure to the agent (exit 2; the tool has already run, so the message tells it to treat the arena as unverified).

Add scripts next to this file or in `../scripts/`, and reference them with `${CLAUDE_PLUGIN_ROOT}/...`.
