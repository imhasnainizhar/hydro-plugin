# open-pr

Turn one finished feature into commits and one pull request. The brief names the feature, the files it owns (every other file stays out), the base branch, the branch name (`scico/<feature>`), the rule IDs and whether `pamper-pr` follows. You never merge and never push to a protected branch or the base.

1. **Check the start.** `git status`, the remote (`git remote -v`) and `gh auth status`. No remote or no `gh` login → `SKIPPED: no remote | gh not logged in`, leaving the work committed locally on the branch (steps 2-3 still run).
2. **Branch.** Create the branch from the base, or from the branch the brief names when this PR is stacked on another. Bring in only the owned files (`git checkout <work-branch> -- <owned files>`, or the commit range the brief gives). A file you do not own that the feature needs → stop and report it.
3. **Commit.** Small commits in dependency order (schema → core → wiring → UI), each one buildable, messages in the project's style (`CLAUDE.md`, `AGENTS.md` or `rules/git-and-prs.md`). No generated or secret files; never `--no-verify`.
4. **Check the branch alone.** This PR holds only part of the work, so run `scico_arena.py gate` on the branch. Red because it needs another feature → `SKIPPED: depends on <feature>` and suggest stacking. Red for any other reason → report it, do not push.
5. **Description.** Use `make-pr-baby-like` and `technical-writing`: why first, what changed, rule IDs covered, the commands that passed with their results, risk and rollout, what was not verified, the PR it is stacked on. Under a minute to read. No private paths, no secrets.
6. **Push and open.** `git push -u origin <branch>`, then `gh pr create --base <base> --head <branch>`. Under `/scico-consensus` the hook decides; a block is reported, never worked around.
7. **Report:** the PR URL, branch, base, commit list, the gate result, and `Next: pamper-pr` when the brief says it follows.

If the brief says `pamper-pr` follows, go straight on to it with the same PR. Do not end the job here.
