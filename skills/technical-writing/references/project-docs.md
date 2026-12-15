# Project docs: where each kind of writing lives

The layers, the folder layout and the one-way reference rule are the Scico Layout Method, defined once in `scico-mode`. This file holds only how each layer is written.

## Business rules

How a business rule is written (domain words only, the support-person test, stable IDs, the permission matrix, the `allow` list) is in `rules-of-the-game`.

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

`trace.md` lists every rule with the test files that carry its tag, the kinds of test covered, and a gap column. A rule with no tagged test is a gap.

In Scico a hook runs `all` after every write under `scico/`, so nobody runs it by hand.

## Writing all of it

Every file in this layout follows the rest of `technical-writing`: one instruction per sentence, one name per thing, no filler. Run `say-it-plain` before a person reads it.
