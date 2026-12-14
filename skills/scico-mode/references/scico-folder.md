# The `scico/` folder: the project's decided truth

Long business and design talks are where decisions fade. A summary drops them, and Co-Chief then writes tests from a half-remembered rule. The `scico/` folder fixes that: **every decision lives in one small, precisely named file the moment it is made**, and every brief points at those files instead of retelling them.

`scico/` is committed to the repo, readable by the user, and the single source Co-Chief and the delegates read. It is *what we are building and why*. How the code is written is a different thing: that is `rules/` (see `rules-folder.md`).

| Folder | Holds | Written by | Read by |
|---|---|---|---|
| `.scico/` | machine state: mode, ledger of the user's own words, state checkpoint, arena seal, findings | hooks, Chief, Co-Chief | Chief, hooks |
| `scico/` | decided truth by category: business rules, data, contract, decisions, scope, budgets | **Chief only** | everyone, as the brief names |
| `rules/` | how code is written: style, CI checks, testing, security | Chief, with the user's yes | agents, only the files the brief names |

## The three laws

1. **One category per file, named for its category.** A reader can tell from the filename whether to open it. Never a catch-all `notes.md`.
2. **Written the moment it is decided.** Same turn as the ledger row, before Chief replies. "I'll write it up later" is how rules fade.
3. **Briefs carry pointers, not prose.** Chief tells Co-Chief and delegates *which files and IDs*, never a paraphrase. If the brief and a file disagree, the file wins and the reader reports `BRIEFING-MISMATCH: <file> vs <brief>`.

## The files

Create a file only when its first row exists. `index.md` is the exception: Chief creates it first and keeps it current.

| File | Category | Holds | IDs |
|---|---|---|---|
| `index.md` | map | one row per file: what it holds, its revision, when to read it; the current batch; open ⚑ items | — |
| `business-rules.md` | what must be true | business rules, desired behaviors, quality bars (`model-the-business`) | `BR-xx`, `BH-xx`, `NF-xx` |
| `glossary.md` | words | one definition per domain term, so "order", "booking" or "settled" mean one thing everywhere | — |
| `data-model.md` | data | entities, identity, relations, constraints, migrations (`model-the-data`) | `E-xx` per entity |
| `interface-contract.md` | entry points | signatures, inputs, outputs, error types for every place a rule is observed (`architect`) | `IF-xx` |
| `design-decisions.md` | why | architecture and design choices with the alternatives rejected (`recipe-pls`) | `D-xx` |
| `scope-and-constraints.md` | limits | in scope, out of scope, deadlines, platforms, stack, budget; anything the user said that bounds the work | `S-xx` |
| `benchmarks.md` | numbers | performance and capacity budgets: the metric, the load, the threshold, the machine, how it is measured | `P-xx` |
| `open-questions.md` | unknowns | questions that block a rule, with who answers and what is assumed meanwhile | `Q-xx` |

Names are fixed so Co-Chief always knows where to look. If the work needs a category that is not here (for example `permissions-matrix.md`), add it, name it for its category, and add its row to `index.md`.

### `index.md` shape

```
# Scico index
Goal: <one line>        Batch in flight: BR-01..BR-07, BH-02, NF-01

| file | holds | rev | last changed | read it when |
|---|---|---|---|---|
| business-rules.md | BR-01..BR-12, BH-01..BH-04, NF-01..NF-02 | 7 | 2026-12-14 | writing or judging any test |
| data-model.md | E-01..E-05 | 3 | 2026-12-13 | tests that touch storage |
| interface-contract.md | IF-01..IF-09 | 4 | 2026-12-14 | before BENCHMARK |
| benchmarks.md | P-01..P-03 | 1 | 2026-12-13 | writing benches |

Open ⚑: Q-02 refund window for gift cards (assumed 30 days until answered)
```

`rev` goes up by one on every change to the file. A reader that remembers an older `rev` knows to re-read.

### Row rules (every file)

- **Stable IDs.** Never renumber or reuse an ID. A replaced row is struck through and points forward: `~~BR-05~~ replaced by BR-12`.
- **One fact per row**, written so it can be tested or checked. If it cannot be, it is a question (`open-questions.md`), not a rule.
- **Each row names its source:** `(U-07)` for a ledger row, `(D-03)` for a decision. That is how a rule is traced back to the user's own words.
- **Header on every file:** `Rev: n | Updated: <date>`. Bump both on every edit and update the row in `index.md`.
- **Secrets never go in.** Names only.

## The flow: ledger → file → brief

```
user says it ─► .scico/rules.md (verbatim, U-xx) ─► the category file (precise, testable) ─► brief points at both
```

1. The user states something. Append the verbatim row to the ledger first.
2. File it where it belongs: a behavior to `business-rules.md`, a term to `glossary.md`, a limit to `scope-and-constraints.md`, a choice to `design-decisions.md`. Set the ledger row's `lives in` to the new ID.
3. Bump `rev` in the file and `index.md`.
4. A change is a new row plus a struck old one in the same turn. Tell Co-Chief (below).

If one sentence from the user belongs in two files ("refunds within 30 days, and keep p95 under 200 ms"), split it into two ledger rows and two file rows.

## Briefing Co-Chief

Co-Chief starts cold and stays standing. Every message to it is a **briefing of pointers**:

```
MODE: CHALLENGE | BENCHMARK | VERDICT | DISPUTE
Batch: BR-01..BR-07, BH-02, NF-01
Read, in order:
  1. scico/index.md
  2. scico/business-rules.md · glossary.md · data-model.md · interface-contract.md · benchmarks.md
  3. coding rules: CLAUDE.md / AGENTS.md, or rules/index.md → testing.md, ci-checks.md
  4. ledger rows that apply: .scico/rules.md U-04, U-09
Changed since your last briefing: BR-04 (refund cap), P-02 (new bench threshold)
```

Co-Chief then:

1. Reads what the briefing names, in that order, and compares each file's `rev` with its notes. A file that moved without being listed under `Changed` is reported as `BRIEFING-MISMATCH`.
2. Reads the coding rules for tests: test framework, layout and naming, the commands CI runs, the bench harness (`testing.md`, `ci-checks.md`, or the equivalent sections of CLAUDE.md or AGENTS.md).
3. Only then starts TDD preparation for the mode: challenge the rules, write the behavior tests and the benches from `benchmarks.md`, red-witness each one.

Chief sends **no** implementation plan and no summary of the rules in its own words. The files are the briefing.

## Briefing a delegate

Same shape, smaller: the slice, its owned files, the `BR`/`IF`/`P` IDs it must satisfy, the rules files to read, done-when. See `delegating.md`.

## Keeping it current

- A rule changes → Chief edits the row, bumps `rev`, sends Co-Chief a `CHALLENGE` or `BENCHMARK` with the ID under `Changed since`. Old tests are rewritten by Co-Chief, never by Chief.
- A decision is reversed → new `D-xx` that supersedes the old; the old stays, struck.
- After compaction, the hook prints `scico/index.md`. Read the files it points to; never reconstruct a rule from the summary.
- `.scico/state.md` points at `scico/`, it does not copy it.

## Edge cases

| Situation | Do |
|---|---|
| Project already has `docs/business-rules.md` | Leave it where it is: set `rules` in `.scico/arena.json` to that path and name it in `index.md`. Do not duplicate |
| User gives a rule that spans two files | Split it into two ledger rows and two file rows |
| Two files disagree | Stop. Before the user's go, ask them; after it, take the stricter reading, log ⚑ and report it in the result; record the outcome as a new row in both |
| A file grows past about 300 lines | Split by area (`business-rules-billing.md`), list both in `index.md`, keep IDs unchanged |
| The user edits a file by hand | Their edit stands. Bump `rev`, and if a rule changed, brief Co-Chief |
| Rules and tests exist, no `scico/` yet (mid-project adoption) | Create `index.md` and move rules in, keeping their IDs; do not renumber |
