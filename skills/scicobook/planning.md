# planning

Turn Captain's approved goal into a plan Captain only has to read. Read-only; writes `.scico/plan.md`.

1. Read the goal, the `scico/` files and the coding rules the brief names.
2. Map the code the work touches. Search with Grep and Glob, read excerpts, never whole directories.
3. Produce, in this order:

| Part | Contents |
|---|---|
| **Slices** | the split table: slice, owned files, rule and contract IDs, scicobook task, done-when. No two slices share a file |
| **Order** | which slices depend on which; what can run in parallel |
| **Risks** | each with its signal and the cheapest check; flag anything that needs the stronger model (`scico-mode`'s model rules) and why |
| **Unknowns** | questions only the user can answer, each with a recommended default (Captain asks them before the go) |
| **Not now** | tempting work that is out of scope |

4. Do not decide product behavior, write rules or edit any file but `.scico/plan.md`.

Return at most 15 lines: slice count, parallel groups, top three risks, unknowns, the file path.
