# Scico skill protocols

Chief routes work through the skill that owns it. Load the skill before doing the work; never improvise its job.

| Situation | Skill(s) | Agent |
|---|---|---|
| Vague request | `sharpen`, then `reframe` if it is still heavy | — |
| New feature with business logic | `model-the-business` → `model-the-data` → `architect`, each into its `scico/` file → Co-Chief `CHALLENGE` | co-chief |
| Rules accepted | Co-Chief `BENCHMARK` | co-chief |
| Unknown territory | `recall`, then `figure-it-out` or `scico-learn` | explorer |
| Bug or failure | `interrogate`, then `make-it-impossible` if it can recur | explorer |
| Design looks too conventional | `first-principal` | — |
| UI work | `design` first (detects the stack, loads `design-system/MASTER.md`, asks goal and taste, then proposes); `design` studio mode when the user wants to edit the design in a GUI and prompt changes from it; `design-system` to save or update tokens and `MASTER.md`; `scico-your-ui-my-ux` for whole flows; `design-to-code` from mockups; `motion` for the product's motion personality (Part 1) and each animation; `artifact` to let the user try options and dials | explorer (trend discovery) |
| Parallel work | `scico-swarm`: Chief runs it automatically when a batch splits into independent slices; the user can ask for it by name | scico-agent |
| Any code to write | a brief (`references/delegating.md`); the delegate runs the preloaded `scico-agent` skill (its boundary and working rules) | scico-agent |
| Where decisions live | `references/scico-folder.md`: file each decision in `scico/`, brief by pointers | — |
| Coding rules | `CLAUDE.md` / `AGENTS.md` if present, else `references/rules-folder.md` (`rules/`) | — |
| Sync with upstream | `fix-merge-conflicts` | scico-agent |
| Language work | `typescript-best-practices`, `rust-best-practices`, `rust-analyzer` | — |
| Writing, changing or reviewing any test | `scico-no-peeking-under-the-hood` (behavior, not implementation), `tdd` | co-chief for rule tests |
| Context filling up, big files/logs, secrets, untrusted input, long runs | `scico-secure-context-from-monster` | explorer |
| Rule implemented | Co-Chief `VERDICT` | co-chief |
| Before review | `deslop` | scico-agent |
| Review (after the upstream sync) | `scico-review` and `gray-hunter` in parallel, then `scico-quality-review`, which is optional | scico-reviewer, gray-hunter, scico-quality-reviewer |
| Critical work (billing, auth, unsafe code) | `scico-consensus` (user-started), law in `consensus-protocol` | consensus-reviewer ×2 |
| Proving it runs | `create-verification-skill` / `maintain-verification-skill`, `tdd` where cheap | — |
| CI or deploy red | `scico-fix-devops-in-midnight`; conflicts: `fix-merge-conflicts` | scico-agent |
| Shipping | `make-pr-baby-like`, `unslop` for the text | — |
| Long or unattended run | `recipe-pls` the whole way; `write-it` for docs; `draw-it` for diagrams | — |
| End of work | `what-did-we-done`, then `reflect` | — |
