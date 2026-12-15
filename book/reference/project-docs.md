---
description: How Scico keeps business rules, implementation and decisions apart, and the script that generates the indexes and checks the layers.
---

# Project docs

A Scico project keeps what it has decided in a `scico/` folder. Three different kinds of writing live there, each in its own place, because each answers a different question for a different reader.

| Kind | Answers | Written in | Folder |
|---|---|---|---|
| **Business rules** | What must be true for the user? | Domain words only | `scico/business/` |
| **Implementation** | How does the system make that true? | Tables, interfaces, architecture | `scico/implementation/` |
| **Decisions** | Why this way and not another? | A short record with the alternatives | `scico/decisions/` |

References run one way. Implementation and decisions cite rule IDs. A rule never cites them. You can change a technology without touching a rule, and a changed rule shows up in every design file that cites it.

```
scico/
  index.md  glossary.md  scope-and-constraints.md  open-questions.md
  business/         members.md, billing.md ...   access.md (who can do what)   index.md (generated)
  implementation/   data-model.md, interface-contract.md, benchmarks.md
  decisions/        D-29-roles-per-workspace.md ...                             index.md (generated)
  trace.md          generated: each rule and the test or check that enforces it
```

## Writing the rules

* Use domain words. A rule says what a person can see or do. Table, column, endpoint, API, SQL, JSON, HTTP, status code, database, middleware, JWT, UUID and framework names do not appear.
* Apply the support-person test. Someone using the product can confirm the rule without reading code.
* Keep numbers in the rule and mechanisms out of it. "10 invites per minute" is a rule. How it is limited is implementation.
* Keep one area per file and one rule per line. IDs are global and stable. `BR-12` stays `BR-12` when it moves between files.
* Split a file that grows past 300 lines.
* In `access.md`, the roles are rows and the actions are columns. Every cell names the rule that grants or denies it. An empty cell is a failure.

## Decisions

One file per decision, named `D-<n>-<slug>.md`:

```
# D-29 Roles are per workspace
Status: active
Rules: BR-01, BR-02

Context, the choice, the alternatives rejected and why.
```

`Status` is `active` or `superseded by D-<n>`. A reversed decision is a new file. The old one stays and points forward.

## The script

`scripts/scico_docs.py` writes the generated files and checks the layers.

```
python3 scripts/scico_docs.py all     write business/index.md, decisions/index.md and trace.md, then check
python3 scripts/scico_docs.py check   check only; exits 1 on any problem
```

The check fails on:

* a technical word in a business rule
* a business file that points at implementation or a decision
* a duplicate rule ID
* an area file over 300 lines
* an access matrix cell with no rule
* an implementation file that cites no rule
* a decision without `Status:` or `Rules:`
* a citation of an unknown or retired rule
* a generated file that is stale

The arena's final gate runs the same check and reports it as `docs:` lines.

### `.scico/docs.json`

```
{
  "allow": ["table"],
  "ban": ["graphql"],
  "checks": { "BR-12": "ci: eslint no-restricted-imports", "BR-20": "review only: tone needs a person" }
}
```

* `allow` lists domain words that look technical in your product, such as a restaurant "table".
* `ban` adds words to the list.
* `checks` registers a rule that something other than a tagged test enforces. The arena then counts the rule as covered, and `trace.md` shows what enforces it. The `guard` job adds these entries.

## The trace

`trace.md` lists every rule with its status, area file, test files, test kinds, registered checks, and a gap column. A rule with no test and no check is a gap. Nobody edits the trace. A script builds it from the test tags.

## Moving an existing project

Move rules from one `business-rules.md` into area files under `scico/business/`, keep every ID, and run the script. Until you move them, the old single file keeps working.
