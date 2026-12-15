# Project docs: where each kind of writing lives

Three kinds of writing, each with one reader and one question. Keep them in separate files. Mixing them makes a rule change look like a technology change, and the reverse.

| Layer | Question | Written in | Folder |
|---|---|---|---|
| **Business rules** | What must be true for the user? | Domain words only | `scico/business/` |
| **Implementation** | How does the system make that true? | Tables, interfaces, architecture | `scico/implementation/` |
| **Decisions** | Why this way and not another? | Short records with alternatives | `scico/decisions/` |

```
scico/
  index.md                 the map of the folder (Captain writes it)
  glossary.md              one definition per domain term
  business/
    index.md               GENERATED: ID, status, file, summary
    access.md              the permission matrix
    <area>.md              members.md, invites.md, billing.md ...
  implementation/
    *.md                   data model, interface contract, architecture
  decisions/
    index.md               GENERATED: one line per decision, with status
    D-<n>-<slug>.md        one decision per file
  trace.md                 GENERATED: rule to test or check, and the gaps
```

## One-way references

Implementation and decisions cite rule IDs. A business file never names an implementation file, a decision, or a design ID (`D-`, `E-`, `IF-`). A technology change then leaves the rules untouched, and a rule change shows up in every design file that cites it.

## Business rules

- **Domain words only.** Table, column, endpoint, API, SQL, JSON, HTTP, status code, database, schema, middleware, JWT, UUID, and library or framework names do not appear. Write what the user can see or do.
- **The support-person test.** Someone who uses the product can confirm the rule without reading code. If they can't, the sentence belongs in implementation.
- **Numbers belong to the rule, mechanisms do not.** "10 invites per minute" is a rule. How it is limited is implementation. "A session lasts 30 days" is a rule. "A JWT" is implementation.
- **One area per file, one rule per line.** Keep global, stable IDs: `BR-12` stays `BR-12` when it moves between files. Never renumber. Retire a rule with `~~BR-05~~ replaced by BR-12`. Split a file that passes 300 lines.
- **The permission matrix is a business file.** Roles are the rows, actions are the columns, and each cell names the rule ID that grants or denies it. The check that enforces it is implementation.
- **A domain word that looks technical** (a restaurant "table", a "database" consultation) goes in `allow` in `.scico/docs.json`. Do not reword the rule to dodge the check.
- Format of a rule line: see `rules-of-the-game`.

## Implementation

- One file per concern: `data-model.md`, `interface-contract.md`, `architecture.md`, or per area when large.
- Every file lists the rule IDs it serves. A file that serves no rule is either dead or hiding a missing rule.
- Describe the how in words, tables and signatures. Do not paste source code.

## Decisions

One file per decision, named `D-<n>-<slug>.md`, with the heading starting with the same ID:

```
# D-29 Roles are per workspace
Status: active
Rules: BR-01, BR-02

Context, the choice, the alternatives rejected and why. Short.
```

- `Status:` is `active` or `superseded by D-<n>`. A reversed decision is a new file. The old one stays and points forward.
- `Rules:` lists the rule IDs the decision affects, or `none` for a purely technical choice.
- Decisions are append-only. Never edit the substance of an accepted one.

## Generated files

`index.md` in `business/` and `decisions/`, and `trace.md`, are written by `scripts/scico_docs.py`. Do not edit them. They are checked for staleness, so a hand edit or a forgotten run fails the check.

```
python3 scripts/scico_docs.py all     write the indexes and the trace, then check
python3 scripts/scico_docs.py check   check only (CI-safe; exits 1 on any problem)
```

The check reports technical words in a business rule, a business file that points at design, a duplicate rule ID, an area file over 300 lines, an implementation file that cites no rule, a decision without `Status:` or `Rules:`, a citation of an unknown or retired rule, and stale generated files.

`trace.md` lists every rule with the test files that carry its tag, the kinds of test covered, other checks registered in `.scico/docs.json` under `checks`, and a gap column. A rule with no test or check is a gap. A rule only a human can judge is registered as `review only`, with the reason.

## Writing all of it

Every file in this layout follows the rest of `technical-writing`: one instruction per sentence, one name per thing, no filler. Run `say-it-plain` before a person reads it.
