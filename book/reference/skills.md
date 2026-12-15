---
description: All 40 skills in one table, most important first.
---

# Skills

Skills are instructions an agent follows for one kind of job. Descriptions are kept short so they cost little on every prompt; the body loads only when a skill is used. Say a skill's name in your request and an agent that can load skills will use it. Sorted by importance, most important first. Skills marked **\*** are internal: preloaded into agents, never called directly.

Credit: several skills are adapted from Lauren Tan's pstack. See [THIRD-PARTY-NOTICES.md](https://github.com/imhasnainizhar/scico-plugin/blob/main/THIRD-PARTY-NOTICES.md).

| # | Skill | What it does |
|---|---|---|
| 1 | `scico-mode` | The whole workflow in one file: talk, tests, build, full suite, review, comments, consensus, done |
| 2 | `scico-swarm` | Parallel scico-agents on independent slices; automatic in Scico mode |
| 3 | `scico-consensus` | `/scico-consensus` only: two blind reviewers must approve before any PR or protected push |
| 4 | `rules-of-the-game` | The rulebook with you: testable business rules (BR), behaviors (BH) and quality bars (NF) |
| 5 | `data-of-the-game` | Entities, constraints, indexes and safe migrations from the rulebook |
| 6 | `architect` | Two shapes, one pick, signatures before code |
| 7 | `tdd` | Bug-targeted tests: name the bug, red first, smallest fix (after Lauren Tan) |
| 8 | `scico-no-peeking-under-the-hood` | Test behavior, not implementation |
| 9 | `fix-merge-conflicts` | Resolve by intent, hunt semantic conflicts, prove with tests |
| 10 | `sharpen` | Make a task deeper, then rewrite the prompt |
| 11 | `figure-it-out` | Make something work when no hint or documentation exists |
| 12 | `interrogate` | Reproduce a bug, then debug it through the review agents |
| 13 | `make-it-impossible` | On demand: guard a mistake an agent made with types, compiler, lint or hooks |
| 14 | `reframe` | Teach the expert words for what you are building |
| 15 | `first-principal` | Rebuild from fundamentals; keep a convention only where it pays |
| 16 | `recall` | Find what was already decided before deciding again |
| 17 | `scico-design` | One UI skill: method (goal, taste, directions), flows, saved tokens, studio mode |
| 18 | `scico-motion` | Motion personality, then each animation |
| 19 | `design-to-code` | Build a finished design faithfully, with proof |
| 20 | `artifact` | Pre-build only: tryable options and prototypes that open in any browser, built by a scico-agent |
| 21 | `scrub-the-diff` | Strip AI clutter from a code diff without changing behavior |
| 22 | `say-it-plain` | Rewrite machine-sounding prose into plain, specific text |
| 23 | `technical-writing` | Docs, READMEs, RFCs, PR text and commit messages; keeps business rules, implementation and decisions in three different places |
| 24 | `recipe-pls` | Append-only decision log with evidence and review flags |
| 25 | `make-pr-baby-like` | Easy-to-review pull requests |
| 26 | `what-did-we-done` | A short status update of what shipped |
| 27 | `reflect` | Turn misses into guards or skill edits |
| 28 | `scico-fix-devops-in-midnight` | CI and deploy triage by severity, safe fixes, incident report |
| 29 | `create-verification-skill` | Generate a project skill that proves the app runs |
| 30 | `maintain-verification-skill` | Keep that skill true without hiding app bugs |
| 31 | `typescript-bestie` | Strict types, unions, boundary validation (loads only for `.ts`/`.tsx`) |
| 32 | `rust-bestie` | Rust standards plus rust-analyzer navigation and diagnostics (loads only for `.rs`) |
| 33 | `scicobook` | \* The 23 fixed jobs scico-agents run ([ScicoBook](scicobook.md)): `feature-slice`, `feature`, `bug-fix`, `refactor`, `hit-the-target`, `review-fix`, `guard`, `stub-contract`, `merge-sync`, `migration`, `ci-cd`, `build-artifact`, `incident`, `forensics`, `prototype`, `planning`, `evaluation`, `triage`, `report`, `design-review`, `run-checks`, `open-pr`, `pamper-pr` |
| 34 | `scico-agent` | \* A scico-agent's boundary (Captain's task executor) |
| 35 | `scico-secure-context-from-monster` | \* Keeping the context lean |
| 36 | `scico-review` | \* Rubric for the bug and security reviewer |
| 37 | `scico-quality-review` | \* Rubric for the maintainability reviewer |
| 38 | `gray-hunter` | \* Rubric for the comment hunter |
| 39 | `consensus-protocol` | \* The blind voters' law |
