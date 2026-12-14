---
description: Common problems and answers.
---

# FAQ and troubleshooting

**The mode didn't survive compaction.** The hooks aren't running. Check `python3 --version` and that the plugin is enabled. `/scico-mode` should print `Scico mode is ON`.

**Chief writes code itself.** It shouldn't under Scico 2.0. Remind it: "Chief orchestrates; delegate this to a scico-agent." The per-prompt hook reminder says the same.

**Co-Chief's tests are wrong.** Tell Chief the corrected *rule*. Chief updates `scico/business-rules.md`, Co-Chief rewrites the tests. Or edit and `seal` them yourself.

**A write was reverted.** The watchdog restored a protected file. Check `gate` for the logged revert; the change belonged to Co-Chief.

**Do I need `rules/`?** No. If you have `CLAUDE.md` or `AGENTS.md`, Scico follows it. `rules/` is offered once when neither exists.

**Can I skip the quality review?** Yes, say so at any time.

**Will it push my code?** No. Syncing upstream into your branch is local. Pushing and PRs happen only when you ask, and under `/scico-consensus` only after two approvals.

**A ballot was rejected.** Read the reason: stale diff (a new commit), dirty tree, or the reviewer edited files. Fix the cause and spawn a fresh reviewer.

**Same rule RED three times.** The stuck limit: Chief stops, investigates with `interrogate`, and asks you.

**Where is my state?** `.scico/` (machine state; usually git-ignored), `scico/` and `rules/` (committed).
