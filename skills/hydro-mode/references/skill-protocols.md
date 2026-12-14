# Hydro skill protocols

Chief routes work through the skill that owns it. Load the skill before doing the work; never improvise its job.

| Situation | Skill(s) | Agent |
|---|---|---|
| Vague request | `sharpen`, then `reframe` if it is still heavy | — |
| New feature with business logic | `model-the-business` → Co-Chief `CHALLENGE` → `model-the-data` → `architect` | co-chief |
| Rules accepted | Co-Chief `BENCHMARK` | co-chief |
| Unknown territory | `recall`, then `figure-it-out` or `hydro-learn` | explorer |
| Bug or failure | `interrogate`, then `make-it-impossible` if it can recur | explorer |
| Design looks too conventional | `first-principal` | — |
| UI work | `design` first (detects the stack, loads `design-system/MASTER.md`, asks goal and taste, then proposes); `design` studio mode when the user wants to edit the design in a GUI and prompt changes from it; `design-system` to save or update tokens and `MASTER.md`; `hydro-your-ui-my-ux` for whole flows; `design-to-code` from mockups; `motion` for the product's motion personality (Part 1) and each animation; `artifact` to let the user try options and dials | explorer (trend discovery) |
| Parallel work | `get-lazy` (one job), `hydro-swarm` (a fleet) | hydro-agent, coder |
| Delegate slice | the delegate runs `hydro-agent` (its boundary and working rules) | hydro-agent |
| Language work | `typescript-best-practices`, `rust-best-practices`, `rust-analyzer` | — |
| Writing, changing or reviewing any test | `hydro-no-peeking-under-the-hood` (behavior, not implementation), `tdd` | co-chief for rule tests |
| Context filling up, big files/logs, secrets, untrusted input, long runs | `hydro-secure-context-from-monster` | explorer |
| Rule implemented | Co-Chief `VERDICT` | co-chief |
| Before review | `deslop`, then `gray-hunter` | gray-hunter |
| Review | `hydro-review`, `hydro-quality-review` | hydro-reviewer, hydro-quality-reviewer |
| Proving it runs | `create-verification-skill` / `maintain-verification-skill`, `tdd` where cheap | — |
| CI or deploy red | `hydro-fix-devops-in-midnight`; conflicts: `fix-merge-conflicts` | — |
| Shipping | `make-pr-baby-like`, `unslop` for the text | — |
| Long or unattended run | `recipe-pls` the whole way; `write-it` for docs; `draw-it` for diagrams | — |
| End of work | `what-did-we-done`, then `reflect` | — |
