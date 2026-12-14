# The `rules/` folder: how code is written here

One huge `CLAUDE.md` is read in full by every agent on every job, and still gets skimmed. `rules/` is the same knowledge cut into **small files, one category each**, so an agent reads only the files its job needs. It covers coding and codebase rules: style, structure and the checks CI runs.

`rules/` is *how code is written*. `scico/` is *what is being built* (`scico-folder.md`).

## Who is in charge: check this first

Run this check at the start of every explicit `/scico-mode` session, and again when the user first states a coding rule.

| Found | Do |
|---|---|
| `CLAUDE.md` or `AGENTS.md` (project root or `.claude/`) | **Follow it.** Do not create `rules/`. Name it in every brief. If it points at other rule files, follow those too |
| No `CLAUDE.md`/`AGENTS.md`, and `rules/index.md` exists | Use `rules/`. Name `rules/index.md` and the relevant files in every brief |
| Both exist | `CLAUDE.md`/`AGENTS.md` wins on conflict. Report the conflict to the user once, don't resolve it silently |
| Neither | **Recommend the setup, once** (below). Carry on without it if the user says no |

Never overwrite or "improve" an existing `CLAUDE.md` or `AGENTS.md`. They are the user's.

### The recommendation

Say it in at most three lines, in the same message as the first rules question, and wait for an answer:

> No `CLAUDE.md` or `AGENTS.md` here. Scico can keep your coding rules in small files under `rules/` (style, CI checks, testing, security…), so each agent reads only what its job needs and nothing is forgotten in a long session. Want me to set it up? I'd draft it from your lint, formatter and CI config and you'd confirm it.

- **Yes** → set it up (below).
- **No** → record `rules/: declined` in `.scico/state.md` and never ask again this project.
- **No answer** → continue the task; ask again only if the user states a coding rule later (offer to file it).

## Setting it up

1. **Discover, don't invent.** Send `explorer` to read the lint, formatter and type config, the CI workflow files, the test setup, `package.json` scripts or `Cargo.toml`, and the last 20 commit messages, and return the facts as `file:line` bullets.
2. **Draft** `rules/index.md` and only the category files the facts support. Every rule is one line, imperative, checkable.
3. **Show the user** the file list and the 5–10 rules that surprise or constrain most. Ask for corrections.
4. **Write the files** after their yes. Record the setup as a ledger row (kind `working`) and a `design-decisions.md` row.

## The files

Create a file only when it has a real rule in it. Names are fixed.

| File | Category | Typical content |
|---|---|---|
| `index.md` | map | one row per file: what it holds and **when to read it** |
| `style.md` | code style | formatting, naming, file and function size, comment policy, imports |
| `architecture.md` | structure | layers, module boundaries, what may import what, where new code goes |
| `ci-checks.md` | what CI runs | the exact commands, in order, that must pass: format, lint, typecheck, test, build |
| `testing.md` | tests | framework, layout, naming, what to mock and what not, bench harness, how to run one test |
| `errors-and-logging.md` | failure | error types, what is thrown versus returned, log levels, what must never be logged |
| `security.md` | safety | input validation, auth checks, secrets, unsafe code policy |
| `dependencies.md` | packages | when a new dependency is allowed, how to pick it, versions policy |
| `git-and-prs.md` | workflow | branch names, commit message shape, PR size, review expectations |
| `lang-typescript.md`, `lang-rust.md`, … | language | only what is specific to this repo beyond the language skills |

### `index.md` shape

```
# Coding rules
Source of truth for how code is written in this repo. Read only the files your job needs.

| file | holds | read it when |
|---|---|---|
| style.md | formatting, naming, size limits | writing or reviewing any code |
| ci-checks.md | the commands CI runs | before saying "done" |
| testing.md | framework, layout, benches | writing or running tests |
| security.md | validation, auth, secrets | touching input, auth, billing or unsafe code |
```

### Rule format

```
- R-style-03  Files stay under 600 lines; split by responsibility, not by size.   enforced by: lint max-lines
- R-ci-01     `pnpm lint && pnpm typecheck && pnpm test` must pass before any commit.   enforced by: CI
- R-test-02   Never mock the database; use the test container.   enforced by: review only
```

- **ID** = `R-<file>-<nn>`, stable, never reused.
- **`enforced by:`** names the check that fails when the rule is broken: a lint rule, a type, a CI job, a hook. `review only` means nothing stops a violation, so it is a candidate for `make-it-impossible`.
- **One line, checkable.** "Write clean code" is not a rule.

## Which agent reads what

The brief names the files. Nobody reads the whole folder.

| Agent | Reads |
|---|---|
| Co-Chief (tests and benches) | `testing.md`, `ci-checks.md`, the `lang-` file |
| scico-agent (a slice) | `style.md`, `architecture.md`, `dependencies.md`, `ci-checks.md`, the `lang-` file, plus `security.md` or `errors-and-logging.md` when the slice touches them |
| scico-reviewer | `security.md`, `errors-and-logging.md`, `ci-checks.md` |
| scico-quality-reviewer | `style.md`, `architecture.md` |
| gray-hunter | the comment policy in `style.md` |
| Chief | `index.md` only, to route; opens a file when it must decide |

When `CLAUDE.md` or `AGENTS.md` is the source instead, the brief says "read `CLAUDE.md`" and the agent reads it whole.

## Keeping it living

`rules/` changes as the project does. Chief is its only writer.

- **A coding rule from the user** ("never use default exports") → ledger row first (kind `working`), then the row in the right file with `enforced by:`. Without `rules/` in use, the ledger row is its home.
- **A mistake that repeats** → `reflect`, then `make-it-impossible`: encode it as a check, then add the rule with `enforced by: <check>`.
- **A review finding that is really a missing rule** → add the rule, then the finding is "already covered next time".
- **A rule nobody can follow or that CI contradicts** → fix the file or the CI; never leave them disagreeing.
- **Drift.** When a rule's `enforced by:` check no longer exists, mark the row `unenforced` and tell the user.

## Edge cases

| Situation | Do |
|---|---|
| A monorepo with different rules per package | `rules/` at the root for shared rules, and `packages/<x>/rules/` for local ones; briefs name both |
| The user's `CLAUDE.md` is huge and they want it split | Offer it once; if yes, move categories into `rules/` and leave `CLAUDE.md` as a short pointer index |
| A coding rule conflicts with a ledger row | The ledger is the user's latest words and wins. Update `rules/` to match (before the user's go, ask whether to update; after it, take the stricter reading, log ⚑ and report it in the result) |
| Agent reports a rule is impossible to follow here | It is a finding, not an exception. Chief decides: fix the code or change the rule (before the user's go, ask the user; after it, take the stricter reading and log ⚑) |
