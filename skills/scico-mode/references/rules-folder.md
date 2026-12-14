# The `rules/` folder: how code is written here

One huge `CLAUDE.md` is read in full on every job and still skimmed. `rules/` is the same knowledge cut into **small files, one category each**, so an agent reads only what its job needs: style, structure and the checks CI runs. (`scico/` is *what is built*; see `scico-folder.md`.)

## Who is in charge: check at the start of every explicit session, and when the user first states a coding rule

| Found | Do |
|---|---|
| `CLAUDE.md` or `AGENTS.md` (root or `.claude/`) | **Follow it.** Do not create `rules/`. Name it in every brief, and follow any rule files it points to |
| No `CLAUDE.md`/`AGENTS.md`, and `rules/index.md` exists | Use `rules/`; name `index.md` and the relevant files in every brief |
| Both | `CLAUDE.md`/`AGENTS.md` wins; report the conflict once, never resolve it silently |
| Neither | **Recommend the setup once**, below |

Never overwrite or "improve" an existing `CLAUDE.md` or `AGENTS.md`: they are the user's.

**The recommendation** (three lines, in the same message as the first rules question): "No `CLAUDE.md` or `AGENTS.md` here. Scico can keep your coding rules in small files under `rules/` (style, CI checks, testing, security…), so each agent reads only what its job needs. Want me to set it up? I'd draft it from your lint, formatter and CI config and you'd confirm." Yes: set it up. No: write `rules/: declined` in `.scico/state.md` and never ask again this project. No answer: carry on, and offer again only if the user later states a coding rule.

## Setting it up

1. **Discover, don't invent.** `explorer` reads the lint, formatter and type config, CI workflows, test setup, `package.json` scripts or `Cargo.toml` and the last 20 commit messages, and returns `file:line` facts.
2. **Draft** `rules/index.md` and only the files the facts support; every rule is one imperative, checkable line.
3. **Show** the file list and the 5–10 rules that constrain most; take corrections.
4. **Write** after their yes, and log a ledger row (kind `working`) and a `design-decisions.md` row.

## The files (create one only when it has a real rule; names are fixed)

`index.md` (one row per file: what it holds and when to read it) · `style.md` (formatting, naming, size, comments, imports) · `architecture.md` (layers, what may import what, where new code goes) · `ci-checks.md` (the exact commands, in order: format, lint, typecheck, test, build) · `testing.md` (framework, layout, naming, mocking, bench harness, running one test) · `errors-and-logging.md` · `security.md` (validation, auth, secrets, unsafe policy) · `dependencies.md` · `git-and-prs.md` · `lang-<language>.md` (only what is specific to this repo).

```
- R-style-03  Files stay under 600 lines; split by responsibility, not by size.   enforced by: lint max-lines
- R-ci-01     `pnpm lint && pnpm typecheck && pnpm test` must pass before any commit.   enforced by: CI
- R-test-02   Never mock the database; use the test container.   enforced by: review only
```

ID `R-<file>-<nn>`, stable, never reused. `enforced by:` names the check that fails when the rule is broken; `review only` means nothing stops a violation, so it is a candidate for `make-it-impossible`. "Write clean code" is not a rule.

## Who reads what (the brief names the files; nobody reads the whole folder)

Arbiter: `testing.md`, `ci-checks.md`, the `lang-` file. scico-agent: `style.md`, `architecture.md`, `dependencies.md`, `ci-checks.md`, the `lang-` file, plus `security.md` or `errors-and-logging.md` when touched. scico-reviewer: `security.md`, `errors-and-logging.md`, `ci-checks.md`. scico-quality-reviewer: `style.md`, `architecture.md`. gray-hunter: the comment policy in `style.md`. Captain: `index.md`, opening a file only to decide. With `CLAUDE.md` or `AGENTS.md` as the source, the brief says "read it" and the agent reads it whole.

## Keeping it living (Captain is the only writer)

- A coding rule from the user: ledger row first (kind `working`), then the row with `enforced by:`. Without `rules/` in use, the ledger row is its home.
- A repeated mistake: `reflect`, then `make-it-impossible`, then the rule with `enforced by: <check>`.
- A review finding that is really a missing rule: add the rule.
- A rule CI contradicts: fix the file or the CI, never leave them disagreeing. A rule whose check no longer exists is marked `unenforced`, and the user is told.

| Situation | Do |
|---|---|
| A monorepo with different rules per package | `rules/` at the root for shared rules and `packages/<x>/rules/` for local ones; briefs name both |
| A huge `CLAUDE.md` the user wants split | Offer once; if yes, move categories into `rules/` and leave `CLAUDE.md` as a short pointer |
| A coding rule conflicts with a ledger row | The ledger wins. Update `rules/` (before the go ask the user; after it take the stricter reading, log ⚑, report it) |
| An agent says a rule cannot be followed here | It is a finding: fix the code or change the rule, decided the same way |
