# The `scico/` folder: the project's decided truth

Long business and design talks are where decisions fade, and Arbiter then tests a half-remembered rule. So **every decision lives in one small, precisely named file the moment it is made**, and every brief points at those files instead of retelling them. `scico/` is committed, readable by the user, and the single source Arbiter and the builders read. It is *what we are building and why*; `rules/` (see `rules-folder.md`) is *how code is written*; `.scico/` is machine state (mode, ledger, checkpoint, arena seal, findings), written by hooks and Captain.

## Three laws

1. **One category per file, named for it.** Never a catch-all `notes.md`.
2. **Written the moment it is decided,** in the same turn as the ledger row, before Captain replies.
3. **Briefs carry pointers, not prose.** If a brief and a file disagree, the file wins and the reader reports `BRIEFING-MISMATCH: <file> vs <brief>`.

## The files

Create a file only when its first row exists; `index.md` first. **Captain is the only writer.** Need another category (say `permissions-matrix.md`)? Add it, name it for the category, add its row to `index.md`.

| File | Holds | IDs |
|---|---|---|
| `index.md` | the map: per file what it holds, its `rev`, last change, when to read it; the batch in flight; open ⚑ items | none |
| `business-rules.md` | rules, behaviors, quality bars (`rules-of-the-game`) | `BR-xx`, `BH-xx`, `NF-xx` |
| `glossary.md` | one definition per domain term | none |
| `data-model.md` | entities, identity, relations, constraints, migrations (`data-of-the-game`) | `E-xx` |
| `interface-contract.md` | signatures, inputs, outputs, error types for every place a rule is observed (`architect`) | `IF-xx` |
| `design-decisions.md` | architecture and design choices with the alternatives rejected (`recipe-pls`) | `D-xx` |
| `scope-and-constraints.md` | in and out of scope, deadlines, platforms, stack, anything the user said that bounds the work | `S-xx` |
| `benchmarks.md` | performance budgets: metric, load, threshold, machine, how measured | `P-xx` |
| `open-questions.md` | questions that block a rule, who answers, what is assumed meanwhile | `Q-xx` |

`index.md` looks like this; `rev` rises by one on every change, so a reader with an older `rev` knows to reread:

```
# Scico index      Goal: <one line>      Batch in flight: BR-01..BR-07, BH-02, NF-01
| file | holds | rev | last changed | read it when |
| business-rules.md | BR-01..BR-12, BH-01..BH-04, NF-01..NF-02 | 7 | 2026-12-14 | writing or judging any test |
| benchmarks.md | P-01..P-03 | 1 | 2026-12-13 | writing benches |
Open ⚑: Q-02 refund window for gift cards (assumed 30 days until answered)
```

**Row rules (every file):** stable IDs, never renumbered or reused (a replaced row is struck: `~~BR-05~~ replaced by BR-12`); one testable fact per row, else it is a question for `open-questions.md`; each row names its source (`(U-07)` ledger, `(D-03)` decision); every file starts with `Rev: n | Updated: <date>`; no secrets, names only.

## The flow: ledger, file, brief

The user says it → verbatim row in `.scico/rules.md` first → the precise, testable row in its category file (set the ledger row's `lives in` to the new ID) → bump `rev` in the file and `index.md` → the brief points at both. A change is a new row plus the old one struck, in the same turn, and Arbiter is told. One sentence that belongs in two files ("refunds within 30 days, and p95 under 200 ms") becomes two ledger rows and two file rows.

## Briefing Arbiter

Every Arbiter is fresh and cold; its memory is `.scico/arbiter-notes.md`. Its first prompt is pointers only:

```
MODE: CHALLENGE | BENCHMARK | DISPUTE | VERDICT          Plugin: <plugin root>
Batch: BR-01..BR-07, BH-02, NF-01
Read, in order: scico/index.md · the scico/ files it needs · the coding rules for tests · ledger rows U-04, U-09
Changed since the last briefing: BR-04 (refund cap), P-02 (new bench threshold)
```

Arbiter reads those in order, compares each file's `rev` with its notes (a file that moved without being listed under `Changed` is a `BRIEFING-MISMATCH`), reads the test rules (framework, layout, commands CI runs, bench harness), then does the mode. Captain sends no implementation plan and no paraphrase of the rules: the files are the briefing. A builder's briefing is the same shape, smaller (`delegating.md`).

## Keeping it current

A changed rule: edit the row, bump `rev`, send Arbiter `CHALLENGE` or `BENCHMARK` with the ID under `Changed`; old tests are rewritten by Arbiter, never Captain. A reversed decision: a new `D-xx` that supersedes the old, which stays struck. After compaction the hook prints `scico/index.md`: read the files it points to, never rebuild a rule from the summary. `.scico/state.md` points at `scico/`, it does not copy it.

| Situation | Do |
|---|---|
| The project already has `docs/business-rules.md` | Leave it: set `rules` in `.scico/arena.json` to that path and name it in `index.md` |
| Two files disagree | Stop. Before the go, ask the user; after it, take the stricter reading, log ⚑, and record the outcome as a new row in both |
| A file passes about 300 lines | Split by area (`business-rules-billing.md`), list both in `index.md`, keep IDs |
| The user edits a file by hand | Their edit stands; bump `rev`, and brief Arbiter if a rule changed |
| Rules and tests exist, no `scico/` yet | Create `index.md` and move the rules in, keeping their IDs |
