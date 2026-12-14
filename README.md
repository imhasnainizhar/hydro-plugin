<p align="center">
  <img src="docs/banner.svg" alt="Scico: an intelligent team of agents in Scico Mode" width="100%">
</p>

Scico is a Claude Code plugin that runs a team of agents in Scico Mode. Business rules come first. An independent agent writes the tests, and code counts as done only when it passes tests its authors didn't write.

The team can't cheat: hooks stop the builders from editing, skipping or weakening those tests. Once you've agreed on the rules, it builds whole apps and features without a human in the loop, and comes back to you only for the decisions that are yours to make.

Plus 44 skills for thinking, building, reviewing, designing and shipping.

Long-form docs, workflows and examples: [book/](book/README.md) (GitBook-ready).

## Install

```bash
npx @thehasnainizhar/scico-plugin
```

Then type `/scico-mode` in a Claude Code session.

The `npx` installer installs the latest Python 3 for you if it's missing (on macOS it installs Homebrew first if needed). If that is not possible it stops with an error telling you to install Python first. Scico's hooks need Python 3. Doing it by hand: check with `python3 --version` (Windows: `python --version`); if it's missing, install it with your OS's built-in tool:

| OS | Command |
|---|---|
| macOS | `xcode-select --install` |
| Windows | `winget install -e --id Python.Python.3.13` |
| Ubuntu / Debian | `sudo apt install -y python3` |
| Fedora | `sudo dnf install -y python3` |

## How it works

`/scico-mode` starts the cycle. Full walkthrough: [skills/scico-mode/README.md](skills/scico-mode/README.md).

```
                    you  ──►  /scico-mode  ──►  Chief (orchestrator, writes no code)
                                                  │
 ┌─► 1 RULES        Chief + you: BR / BH / NF rules, filed in scico/ and .scico/rules.md
 │                                                │
 │   2 TESTS        Co-Chief reads briefing pointers, scico/ and rules/, then writes
 │                  sealed red tests and benches (TDD); a scico-agent adds stubs
 │                                                │
 │   3 BUILD        scico-agents build; independent slices fan out via scico-swarm
 │                                                │
 │   4 VERDICT      Co-Chief reruns tests, Chief runs verify on the seal
 │                                                │── RED ──► back to 3 (stuck after 3 cycles: ask you)
 │                                                ▼ GREEN
 │   5 SYNC &       5a  merge upstream into the branch, rerun the suite
 │     REVIEW       5b  scico-reviewer + gray-hunter
 │                  5c  scico-quality-reviewer (optional)
 │                                                │
 │   6 REFACTOR     Chief accepts or rejects each finding; scico-agents fix
 │                                                │── any code change ──► back to 4
 │                                                ▼
 │   7 FINAL GATE   scico_arena.py gate, Co-Chief verdict, verify, CI checks
 │                                                │── RED ──► back to 3
 │                                                ▼ GREEN
 │                              ┌─────────────────┴─────────────────┐
 │                              │ /scico-consensus not on           │ /scico-consensus on (optional)
 │                              ▼                                   ▼
 │                            DONE              8 CONSENSUS   2 fresh, blind reviewers vote on one
 │                                                            committed diff; any new commit voids votes
 │                                                                  │── BLOCK ──► back to 3
 │                                                                  ▼ both APPROVE + gate green
 │                                                                DONE
 │
 └── a new or changed rule, at any time, returns to 2 (Co-Chief rewrites its tests)
```

Chief is the orchestrator: it decides, keeps every decision in `scico/`, briefs Co-Chief with pointers, and hands **all** code to `scico-agent` delegates (in parallel via `scico-swarm` when slices are independent). Co-Chief prepares the tests and benches (TDD). After the build the branch is synced with its upstream, then `scico-reviewer` and `gray-hunter` run, then `scico-quality-reviewer` (optional: say so and it is skipped).

### Two folders keep decisions from fading

| Folder | Holds |
|---|---|
| `scico/` | the decided truth, one small file per category: `business-rules.md`, `glossary.md`, `data-model.md`, `interface-contract.md`, `design-decisions.md`, `scope-and-constraints.md`, `benchmarks.md`, `open-questions.md`, plus `index.md`. Chief writes each the moment something is decided; briefs are pointers into them |
| `rules/` | how code is written (style, architecture, CI checks, testing, security), in small category files so agents read only what they need. Used only when the project has no `CLAUDE.md` or `AGENTS.md`; if either exists Scico follows it, and if neither does Scico recommends this setup once |

Details: [scico-folder](skills/scico-mode/references/scico-folder.md), [rules-folder](skills/scico-mode/references/rules-folder.md), [delegating](skills/scico-mode/references/delegating.md).

### Rules you say once stay said

Long business, design and planning talks are where rules get lost: compaction summarizes, and a rule mentioned once forty turns ago is what a summary drops. In Scico mode, Chief appends every rule, preference, constraint and decision you state to `.scico/rules.md`, in your own words, before it replies. Delegates and Co-Chief read that ledger at the start of every job, and Co-Chief blocks a business rule that was lost or changed on its way into `scico/business-rules.md`. The verbatim ledger is filed into its `scico/` category file in the same turn.

Scico mode itself also survives compaction. The mode is recorded per session in `.scico/mode.json`. Every prompt you send gets a one-line reminder ("you are Chief, record any rule first"), and after a compaction a banner puts back the mode and the whole ledger, ahead of the summary. `stop scico` turns it off.

<p align="center">
  <img src="docs/arena.svg" alt="The arena: Chief writes rules and production code, Co-Chief writes the tests; hooks block, revert and gate any crossing" width="100%">
</p>

### Critical work: `/scico-consensus`

Type `/scico-consensus` to add phase 8 for this session, an extension of Scico mode for security-critical work (billing, auth, unsafe Rust). No pull request is opened, merged or marked ready, and nothing is pushed to a protected branch, until two independent `consensus-reviewer` agents approve the same committed diff and the gate is green at that commit. Hooks enforce it for the main chat and every subagent. Only you can start it (Claude can't load it on its own), and only you can turn it off, by running `scico_consensus.py off` in your own terminal. Otherwise it ends with the session.

| Reviewers | Rule |
|---|---|
| fresh | each vote comes from a new agent; one that edited files can't vote |
| blind | reviewers can't see the tally or each other's ballots |
| bound to the diff | a ballot names the head commit and diff hash; any new commit voids every vote |
| BLOCK wins | a BLOCK needs a `path:line \| failure scenario`; a disputed one goes to a third fresh reviewer, then to you (`scico_consensus.py overrule`) |

UI and design work: [skills/design/README.md](skills/design/README.md).

<p align="center">
  <img src="docs/team.svg" alt="Scico's 8 agents and 44 skills, grouped by area" width="100%">
</p>

<p align="center">
  <img src="docs/boundaries.svg" alt="Boundaries: you talk only to Chief; Chief orchestrates and writes no production code; scico-agents write it; an arena wall enforced by hooks separates them from Co-Chief, who writes the tests; reviewers are read-only; Chief alone writes the rules ledger" width="100%">
</p>

## Agents

| Agent | Role | Preloaded skills | Skills it drives |
|---|---|---|---|
| [chief](agents/chief.md) | Main chat under `/scico-mode`. Orchestrator: writes business rules and the data model into `scico/`, designs, briefs, delegates all code and runs the cycle. Writes no production code | — | [scico-mode](skills/scico-mode/SKILL.md), [arena-of-legends](skills/arena-of-legends/SKILL.md), [model-the-business](skills/model-the-business/SKILL.md), [model-the-data](skills/model-the-data/SKILL.md), [architect](skills/architect/SKILL.md), [scico-swarm](skills/scico-swarm/SKILL.md), [recipe-pls](skills/recipe-pls/SKILL.md) |
| [co-chief](agents/co-chief.md) | Standing side agent. Takes Chief's briefing, reads `scico/` and the coding rules, then prepares TDD: challenges rules, writes behavior tests and benches, returns verdicts. Tests only | [arena-of-legends](skills/arena-of-legends/SKILL.md), [scico-no-peeking-under-the-hood](skills/scico-no-peeking-under-the-hood/SKILL.md), [tdd](skills/tdd/SKILL.md), [interrogate](skills/interrogate/SKILL.md) | — |
| [scico-agent](agents/scico-agent.md) | The builder: every slice, stub, script, fix and branch sync Chief delegates | [scico-agent](skills/scico-agent/SKILL.md), [tdd](skills/tdd/SKILL.md), [scico-no-peeking-under-the-hood](skills/scico-no-peeking-under-the-hood/SKILL.md), [scico-secure-context-from-monster](skills/scico-secure-context-from-monster/SKILL.md) | [typescript-best-practices](skills/typescript-best-practices/SKILL.md), [rust-best-practices](skills/rust-best-practices/SKILL.md), [rust-analyzer](skills/rust-analyzer/SKILL.md), [deslop](skills/deslop/SKILL.md) |
| [explorer](agents/explorer.md) | Read-only search of the codebase and the web (design trends, docs). Haiku | — | — |
| [scico-reviewer](agents/scico-reviewer.md) | Bugs, security, broken rules. Read-only | [scico-review](skills/scico-review/SKILL.md), [scico-secure-context-from-monster](skills/scico-secure-context-from-monster/SKILL.md) | — |
| [scico-quality-reviewer](agents/scico-quality-reviewer.md) | Maintainability audit. Read-only | [scico-quality-review](skills/scico-quality-review/SKILL.md), [typescript-best-practices](skills/typescript-best-practices/SKILL.md), [rust-best-practices](skills/rust-best-practices/SKILL.md) | — |
| [gray-hunter](agents/gray-hunter.md) | Comment verdicts (KILL / ENCODE / RESHAPE / HOLD / SPARE). Read-only | [gray-hunter](skills/gray-hunter/SKILL.md) | — |
| [consensus-reviewer](agents/consensus-reviewer.md) | Independent voter under `/scico-consensus`: reviews the committed diff on its own, votes APPROVE or BLOCK blind. Read-only | [consensus-protocol](skills/consensus-protocol/SKILL.md), [scico-review](skills/scico-review/SKILL.md), [scico-quality-review](skills/scico-quality-review/SKILL.md) | — |

Preloaded skills are loaded into the agent when it starts (the `skills:` field in its frontmatter). Read-only agents have no Skill tool, so everything they need is preloaded.

### Asking for a skill by name

Say the skill in your request ("use `design` in studio mode", "run `interrogate` on this") and the agent loads it, if it has the Skill tool. Agents with a `tools:` allowlist don't, so they only ever have their preloaded skills.

| Agent | Loads any skill you name | Otherwise limited to |
|---|---|---|
| chief (main chat) | yes | — |
| scico-agent | yes (no `tools:` list, so it inherits Skill) | — |
| co-chief | no | arena-of-legends, scico-no-peeking-under-the-hood, tdd, interrogate |
| scico-reviewer | no | scico-review, scico-secure-context-from-monster |
| scico-quality-reviewer | no | scico-quality-review, typescript-best-practices, rust-best-practices |
| gray-hunter | no | gray-hunter |
| consensus-reviewer | no | consensus-protocol, scico-review, scico-quality-review |
| explorer | no | none |

To give a subagent a skill it can't load, ask Chief to name it in the brief to scico-agent, or add it to that agent's `skills:` list.

## Skills

### Workflow

| Skill | What it does |
|---|---|
| [scico-mode](skills/scico-mode/SKILL.md) | Entry point: the self-cycling, test-gated dev workflow (rules → tests → build by delegates → verdict → sync and review → refactor → gate) |
| [arena-of-legends](skills/arena-of-legends/SKILL.md) | The law: who writes code, who writes tests, rounds, modes, disputes, verdict states |
| [scico-agent](skills/scico-agent/SKILL.md) | Internal, preloaded into scico-agent and co-chief (not user-invocable). Keeps a delegate inside its boundary: accepts a brief, owns only its files, builds, verifies and reports |
| [scico-swarm](skills/scico-swarm/SKILL.md) | Fan out: runs automatically in Scico mode when a batch splits into independent slices; you can call it by name. Partition, race, gauntlet or scout |
| [scico-consensus](skills/scico-consensus/SKILL.md) | `/scico-consensus` only: phase 8 for this session. No PR or protected push until two independent reviewers approve the committed diff |
| [consensus-protocol](skills/consensus-protocol/SKILL.md) | Internal, preloaded into consensus-reviewer. The reviewers' law: independence, blind ballots, APPROVE vs BLOCK, resolving a disputed BLOCK |

### Business and data

| Skill | What it does |
|---|---|
| [model-the-business](skills/model-the-business/SKILL.md) | Interview the user and write testable business rules (BR) and behaviors (BH) |
| [model-the-data](skills/model-the-data/SKILL.md) | Entities, constraints, indexes and safe migrations from the rules |

### Testing and verification

| Skill | What it does |
|---|---|
| [tdd](skills/tdd/SKILL.md) | Red → green → refactor, for Chief and delegates |
| [scico-no-peeking-under-the-hood](skills/scico-no-peeking-under-the-hood/SKILL.md) | Test behavior, not implementation (the two-edit test) |
| [create-verification-skill](skills/create-verification-skill/SKILL.md) | Generate a project skill that drives the app like a user |
| [maintain-verification-skill](skills/maintain-verification-skill/SKILL.md) | Re-run and correct the verify skill; never mask app bugs |

### Thinking

| Skill | What it does |
|---|---|
| [sharpen](skills/sharpen/SKILL.md) | Turn a vague ask into goal, done-checks, constraints and non-goals |
| [reframe](skills/reframe/SKILL.md) | Restate a problem through 9 lenses to find the simpler solution |
| [first-principal](skills/first-principal/SKILL.md) | Rebuild from fundamentals; keep conventions only for named reasons |
| [figure-it-out](skills/figure-it-out/SKILL.md) | Hypotheses and cheap discriminating experiments for unknowns |
| [interrogate](skills/interrogate/SKILL.md) | Root-cause bugs: repro, verified vs assumed links, prove the fix |
| [architect](skills/architect/SKILL.md) | Types, module map, signatures and seams before code |
| [make-it-impossible](skills/make-it-impossible/SKILL.md) | Guard a mistake class at the highest rung: types → compiler → CI → hooks |
| [scico-learn](skills/scico-learn/SKILL.md) | Learn code, tools or domains deeply from first principles |
| [draw-it](skills/draw-it/SKILL.md) | Architecture, sequence, state and ER diagrams (Mermaid, eraser.io) |

### UI and design

| Skill | What it does |
|---|---|
| [design](skills/design/SKILL.md) | Detect the stack, load the saved system, ask goal and taste, then propose from 8px-grid primitives and 16 styles in priority order; pre-delivery checklist. Studio mode: a live page with GUI controls for every token and a prompt box, read back and redrawn each round |
| [design-system](skills/design-system/SKILL.md) | `design-system/MASTER.md` and page overrides: three-layer tokens incl. motion, CSS/DTCG export, component specs |
| [motion](skills/motion/SKILL.md) | Part 1: the product's motion personality and language (tone matrix, 4 personalities, restraint rules). Part 2: each animation: named curves, duration bands, stagger caps, the 1/3 rule, diagnosis table, 30 motion styles |
| [scico-your-ui-my-ux](skills/scico-your-ui-my-ux/SKILL.md) | Full UX pass: product-type reasoning, dials, flows, every state, RTL, validation; outputs `MASTER.md` |
| [design-to-code](skills/design-to-code/SKILL.md) | Implement a Claude Design / Figma / screenshot design faithfully, with a token-compliance pass and per-stack notes |
| [artifact](skills/artifact/SKILL.md) | Tryable options panels, motion labs and a dials panel; notifies when ready |

### Review and code quality

| Skill | What it does |
|---|---|
| [scico-review](skills/scico-review/SKILL.md) | Bugs and security rubric with failure scenarios |
| [scico-quality-review](skills/scico-quality-review/SKILL.md) | Maintainability rubric: 1,000-line files, spaghetti, abstractions |
| [gray-hunter](skills/gray-hunter/SKILL.md) | The only comment skill: verdicts, and encoding constraints as structure |
| [deslop](skills/deslop/SKILL.md) | Remove AI code slop without changing behavior |
| [unslop](skills/unslop/SKILL.md) | Remove AI tells from prose |

### Process and memory

| Skill | What it does |
|---|---|
| [recipe-pls](skills/recipe-pls/SKILL.md) | Append-only decision log with evidence and review flags |
| [write-it](skills/write-it/SKILL.md) | Docs, specs and RFCs written for a specific reader |
| [recall](skills/recall/SKILL.md) | Find what was already decided before deciding again |
| [reflect](skills/reflect/SKILL.md) | Turn misses into guards, skill edits or memory |
| [what-did-we-done](skills/what-did-we-done/SKILL.md) | Summarize outcomes, verification and open items |
| [make-pr-baby-like](skills/make-pr-baby-like/SKILL.md) | Small, why-first, easy-to-review pull requests |
| [fix-merge-conflicts](skills/fix-merge-conflicts/SKILL.md) | Resolve by intent, hunt semantic conflicts, prove with tests |
| [scico-fix-devops-in-midnight](skills/scico-fix-devops-in-midnight/SKILL.md) | CI/deploy triage by severity, safe fixes, mobile notifications |
| [scico-secure-context-from-monster](skills/scico-secure-context-from-monster/SKILL.md) | Context management, loaded by `/scico-mode`: the rules ledger, checkpoint state, compact, keep secrets out |

### Languages

| Skill | What it does |
|---|---|
| [typescript-best-practices](skills/typescript-best-practices/SKILL.md) | Strict types, unions, boundary validation, async correctness |
| [rust-best-practices](skills/rust-best-practices/SKILL.md) | Ownership, lifetimes, errors, unsafe, async, performance |
| [rust-analyzer](skills/rust-analyzer/SKILL.md) | LSP-first navigation and reading compiler diagnostics |

## Hooks

| Event | Script | Does |
|---|---|---|
| `SessionStart` (startup, resume, compaction) | [hooks/restore-state.sh](hooks/restore-state.sh) | puts `.scico/state.md` back into context, so the saved state survives `/compact` and new sessions; warns when files changed after the checkpoint (stale state) |
| `SessionStart`, `UserPromptSubmit`, `PostToolUse` (Bash) | [scripts/scico_mode.py](scripts/scico_mode.py) | remembers that the session is in Scico mode: `/scico-mode` or `MODE on` turns it on, `stop scico` turns it off; every prompt gets a one-line reminder, and after compaction the mode and the whole rules ledger (`.scico/rules.md`) are put back |
| `PreCompact` | [hooks/snapshot-state.sh](hooks/snapshot-state.sh) | writes `.scico/snapshot.md` (branch, git status, recent commits) just before compaction, as a backup when no fresh checkpoint was written |
| `PreToolUse` (every tool; checks Edit, Write, MultiEdit, NotebookEdit, Bash) | [scripts/scico_arena.py](scripts/scico_arena.py) `guard` | blocks Chief's side from writing Co-Chief's tests, fixtures, runner config and snapshots, and Co-Chief from writing production code. Inactive until Co-Chief writes `.scico/arena.json` |
| `PostToolUse` (every tool) | [scripts/scico_arena.py](scripts/scico_arena.py) `watch` | seals Co-Chief's changes automatically; reverts any other change to its files from a trusted copy outside the project, however it was made, and logs it |

The final gate is one command (`scico_arena.py gate`) and flags every revert. The watchdog also runs after a tool call that fails (`PostToolUseFailure`).

### Changing a test yourself

The hooks only stop Claude. You, the human, can always change or loosen a test:

1. The usual way: tell Claude the new rule. Chief updates the rule, and Co-Chief rewrites the test.
2. Directly: edit the test in your own editor, then run this **in your own terminal** (Claude's side is blocked from running it):

```bash
python3 "$(find ~/.claude/plugins -name scico_arena.py | head -n 1)" seal
```

Type `SEAL` when asked. That accepts Co-Chief's files exactly as they are now. It runs only from a person's terminal (an interactive TTY, outside Claude Code), and the final gate lists every use so you can confirm each was you. Without it, the watchdog puts your edit back on Claude's next tool call.
 See [arena-of-legends](skills/arena-of-legends/SKILL.md#enforcement).

More: [hooks/README.md](hooks/README.md).

## Layout

```
.claude-plugin/   plugin.json, marketplace.json
agents/           8 agents
skills/<name>/    SKILL.md (+ references/ for catalogs and protocols)
hooks/            hooks.json and scripts
scripts/          scico_arena.py (guard, watch, seal, verify, coverage, gate), scico_consensus.py (on, vote, PR gate, off) and their tests
evals/            behavior evals for the plugin itself (claude plugin eval)
```

## Testing Scico itself

See [evals/README.md](evals/README.md).
