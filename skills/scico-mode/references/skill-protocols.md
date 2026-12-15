# Skill routing

Captain routes work through the skill that owns it. Load it before the work; never improvise its job. Skills marked **internal** are preloaded into agents and never called by hand.

| Situation | Skill(s) | Who runs it |
|---|---|---|
| Vague request | `sharpen`, then `reframe` if still heavy | Captain |
| New feature with business logic | `rules-of-the-game` → `data-of-the-game` → `architect`, each into its `scico/` file → Arbiter `CHALLENGE` | Captain, Arbiter |
| Rules accepted | Arbiter `BENCHMARK` | Arbiter |
| Unknown with no known path | `recall`, then `figure-it-out` | scico-agent (`explorer` for searching) |
| Bug or failure | `interrogate` (reproduce, then debug through the review agents) | scico-agent, reviewers |
| A mistake class a review caught (any `critical`, `bug`, `risk`, `edge` or `major` finding) | `make-it-impossible` through the `guard` scicobook task, in CI where possible; one agent per class | scico-agent |
| Design looks too conventional | `first-principal` | Captain |
| UI work | `scico-design` first (stack, tokens, flows, taste, studio mode); `scico-motion` for animation; `design-to-code` from mockups; `artifact` (pre-build only) to let the user try options in a browser | scico-agent |
| Parallel work | `scico-swarm`, automatic when a batch splits into independent slices | scico-agent ×N |
| Any code, CI/CD, release, artifact or big git job | a brief (`delegating.md`) naming a **`scicobook`** task | scico-agent |
| Where decisions live | `scico-folder.md`: file each decision in `scico/`, brief by pointers | Captain |
| Coding rules | `CLAUDE.md` / `AGENTS.md`, else `rules-folder.md` | Captain |
| Sync with upstream | `fix-merge-conflicts` (the `merge-sync` scicobook task) | scico-agent |
| Language work | `typescript-bestie`, `rust-bestie` (load only when `.ts`/`.tsx`/`.rs` files are in play) | scico-agent |
| Writing or reviewing a test | `scico-no-peeking-under-the-hood`, `tdd` (test budget) | Arbiter, scico-agent |
| Context filling up, big logs, secrets, untrusted input | `scico-secure-context-from-monster` (internal) | Captain |
| Rule implemented | Arbiter `VERDICT`, batched | Arbiter |
| Review (after sync, on `.scico/review.diff`) | `scico-review`, `gray-hunter`, `scico-quality-review` (internal, run by their agents) | reviewers |
| Critical work (billing, auth, unsafe) | `scico-consensus` (user-started); `consensus-protocol` is internal | consensus-reviewer ×2 |
| Proving it runs | `create-verification-skill` / `maintain-verification-skill` | scico-agent |
| CI or deploy red | `scico-fix-devops-in-midnight` | scico-agent |
| Shipping | `make-pr-baby-like`, `technical-writing` for the text | scico-agent |
| Docs, READMEs, PR text | `technical-writing` | scico-agent |
| Long or unattended run | `recipe-pls` the whole way | Captain |
| End of work | `what-did-we-done`, then `reflect` | Captain |
