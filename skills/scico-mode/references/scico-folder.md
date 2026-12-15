# The `scico/` folder: the project's decided truth

Long business and design talks are where decisions fade, and Arbiter then tests a half-remembered rule. So **every decision lives in one small, precisely named file the moment it is made**, and every brief points at those files instead of retelling them. `scico/` is committed, readable by the user, and the single source Arbiter and the builders read. It is *what we are building and why*; `rules/` (see `rules-folder.md`) is *how code is written*; `.scico/` is machine state (mode, ledger, checkpoint, arena seal, findings), written by hooks and Captain.

**Everything written here follows `technical-writing`, and the layout below is defined in `../../technical-writing/references/project-docs.md`.** Read it before writing the first file. The short version: business rules, implementation and decisions are three layers in three places, references run one way (implementation and decisions cite rules, never the reverse), and the indexes and the trace are generated.

## Three laws

1. **One category per file, named for it.** Never a catch-all `notes.md`.
2. **Written the moment it is decided,** in the same turn as the ledger row, before Captain replies.
3. **Briefs carry pointers, not prose.** If a brief and a file disagree, the file wins and the reader reports `BRIEFING-MISMATCH: <file> vs <brief>`.

## The layout

Create a file only when its first row exists. **Captain is the only writer** of hand-written files; `scripts/scico_docs.py` writes the generated ones.

```
scico/
  index.md                 the map: what is where, the batch in flight, open ⚑ items
  glossary.md              one definition per domain term
  scope-and-constraints.md in and out of scope, deadlines, platforms, stack (S-xx)
  open-questions.md        what blocks a rule, who answers, what is assumed (Q-xx)
  business/                what must be true, in domain words
    index.md               GENERATED
    access.md              the permission matrix, once there are two or more roles
    <area>.md              members.md, billing.md ...   BR-xx, BH-xx, NF-xx
  implementation/          how it is built; each file cites the rule IDs it serves
    data-model.md          entities and constraints (E-xx)       (data-of-the-game)
    interface-contract.md  signatures and error types (IF-xx)    (architect)
    benchmarks.md          performance budgets (P-xx)
  decisions/               why
    index.md               GENERATED
    D-<n>-<slug>.md        one decision per file: Status, Rules, the alternatives rejected   (recipe-pls)
  trace.md                 GENERATED: rule to test or check, and the gaps
```

| Where | Skill that writes it |
|---|---|
| `business/` | `rules-of-the-game` |
| `implementation/data-model.md` | `data-of-the-game` |
| `implementation/interface-contract.md`, architecture | `architect` |
| `decisions/` | `recipe-pls`, `architect` |

`index.md` is short, and `rev` rises by one on every change so a reader with an older `rev` knows to reread:

```
# Scico index      Goal: <one line>      Batch in flight: BR-01..BR-07, BH-02, NF-01
| path | holds | rev | last changed | read it when |
| business/members.md | BR-01..BR-12 | 7 | 2026-12-14 | writing or judging any test |
| implementation/interface-contract.md | IF-01..IF-09 | 2 | 2026-12-14 | building a slice |
Open ⚑: Q-02 refund window for gift cards (assumed 30 days until answered)
```

**Row rules (every hand-written file):** stable IDs, never renumbered or reused (a replaced row is struck: `~~BR-05~~ replaced by BR-12`); one testable fact per row, else it is a question for `open-questions.md`; each row names its source (`(U-07)` ledger, `(D-03)` decision) **except in `business/`, which points at nothing but the ledger**; every file starts with `Rev: n | Updated: <date>`; no secrets, names only.

## Generated files and the check

```
python3 <plugin>/scripts/scico_docs.py all     write business/index.md, decisions/index.md, trace.md, then check
python3 <plugin>/scripts/scico_docs.py check   check only
```

Run `all` at the end of every phase that changed a file in `business/`, `implementation/` or `decisions/`, and again before the final gate. A scico-agent runs it; Captain reads the problem count. The check fails on: a technical word in a business rule, a business file that points at design, a duplicate rule ID, an area file over 300 lines, an implementation file that cites no rule, a decision without `Status:` or `Rules:`, a citation of an unknown or retired rule, and a stale generated file. Never edit a generated file. Never silence the check by deleting the offending line; fix the layer it came from. A domain word that looks technical goes in `allow` in `.scico/docs.json`; a check outside the tests (a lint rule, a CI job) is registered under `checks` there so `trace.md` shows the rule as covered.

The arena reads rules from `business/` when it exists (`rules` in `.scico/arena.json` may name a folder or one file). A project that still has one `business-rules.md` keeps working; split it when it passes about 20 rules.

## The flow: ledger, file, brief

The user says it → verbatim row in `.scico/rules.md` first → the precise, testable row in its category file (set the ledger row's `lives in` to the new ID) → bump `rev` in the file and `index.md` → run `scico_docs.py all` → the brief points at both. A change is a new row plus the old one struck, in the same turn, and Arbiter is told. One sentence that belongs in two layers ("refunds within 30 days, held in a `refunds` table") becomes two rows: the rule in `business/`, the table in `implementation/`.

## Briefing Arbiter

Every Arbiter is fresh and cold; its memory is `.scico/arbiter-notes.md`. Its first prompt is pointers only:

```
MODE: CHALLENGE | BENCHMARK | DISPUTE | VERDICT          Plugin: <plugin root>
Batch: BR-01..BR-07, BH-02, NF-01
Read, in order: scico/index.md · scico/business/<areas> · the coding rules for tests · ledger rows U-04, U-09
Changed since the last briefing: BR-04 (refund cap), P-02 (new bench threshold)
```

Arbiter reads the business rules and the test rules, not the implementation: its tests describe behavior, so a refactor never changes one. It compares each file's `rev` with its notes (a file that moved without being listed under `Changed` is a `BRIEFING-MISMATCH`), then does the mode. Captain sends no implementation plan and no paraphrase of the rules: the files are the briefing. A builder's briefing is the same shape plus the `implementation/` files for its slice (`delegating.md`).

## Keeping it current

A changed rule: edit the row, bump `rev`, send Arbiter `CHALLENGE` or `BENCHMARK` with the ID under `Changed`; old tests are rewritten by Arbiter, never Captain. A reversed decision: a new `D-<n>` file that supersedes the old, which stays and gets `Status: superseded by D-<n>`. After compaction the hook prints `scico/index.md`: read the files it points to, never rebuild a rule from the summary. `.scico/state.md` points at `scico/`, it does not copy it.

| Situation | Do |
|---|---|
| The project already has `docs/business-rules.md` | Leave it: set `rules` in `.scico/arena.json` to that path and name it in `index.md` |
| Two files disagree | Stop. Before the go, ask the user; after it, take the stricter reading, log ⚑, and record the outcome as a new row in both |
| An area file passes 300 lines | The check fails: split it by area, keep IDs, regenerate the index |
| The user edits a file by hand | Their edit stands; bump `rev`, run `all`, and brief Arbiter if a rule changed |
| Rules and tests exist, no `scico/` yet, or the old flat layout | The user migrates it. Never move files unasked. The old flat layout keeps working until they do |
| A sentence mixes a rule and a mechanism | Split it: the user-visible part to `business/`, the mechanism to `implementation/` with a citation |
