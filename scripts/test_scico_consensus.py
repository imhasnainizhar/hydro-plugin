import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scico_consensus as hc  # noqa: E402

SCRIPT = "python3 /plugin/scripts/scico_consensus.py"
REVIEWER = "scico:consensus-reviewer"


def git(root, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=root,
                          capture_output=True, text=True, check=True).stdout.strip()


def repo():
    root = tempfile.mkdtemp()
    git(root, "init", "-q", "-b", "main")
    write(root, "app.py", "x = 1\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    git(root, "checkout", "-q", "-b", "feature")
    write(root, "app.py", "x = 2\n")
    git(root, "commit", "-qam", "change")
    return root


def write(root, rel, text):
    with open(os.path.join(root, rel), "w") as f:
        f.write(text)


def bash(command, session="s1", agent_type=None, agent_id=None, root=None):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "session_id": session, "cwd": root or "/"}
    if agent_type:
        event["agent_type"] = agent_type
        event["agent_id"] = agent_id or "a1"
    return event


class Base(unittest.TestCase):
    def setUp(self):
        self.root = repo()
        self.store = tempfile.mkdtemp()
        os.chmod(self.store, 0o700)

    def guard(self, event):
        event.setdefault("cwd", self.root)
        return hc.guard(event, self.root, self.store)

    def watch(self, event):
        event.setdefault("cwd", self.root)
        return hc.watch(event, self.root, self.store)

    def turn_on(self, session="s1"):
        event = bash(f"{SCRIPT} on --base main", session=session, root=self.root)
        self.assertIsNone(self.guard(event))
        self.assertIn("ON", self.watch(event))

    def vote(self, agent_id, verdict="APPROVE", extra="--summary looks right", head=None, diff=None):
        h, d = hc.diff_state(self.root, "main")
        command = f"{SCRIPT} vote {verdict} --head {head or h} --diff {diff or d} {extra}"
        event = bash(command, agent_type=REVIEWER, agent_id=agent_id, root=self.root)
        self.assertIsNone(self.guard(event))
        return self.watch(event)

    def gate_green(self):
        hc.record_gate_green(self.root, self.store, git(self.root, "rev-parse", "HEAD"))

    def ready(self):
        self.vote("r1")
        self.vote("r2")
        self.gate_green()

    def pr(self, session="s1", agent_type=None):
        return self.guard(bash("gh pr create --fill", session=session, agent_type=agent_type, root=self.root))


class Activation(Base):
    def test_off_by_default(self):
        self.assertIsNone(self.pr())

    def test_on_blocks_pr_for_this_session(self):
        self.turn_on()
        self.assertIn("consensus", self.pr().lower())

    def test_other_sessions_are_not_affected(self):
        self.turn_on("s1")
        self.assertIsNone(self.pr(session="s2"))

    def test_subagents_of_the_session_are_gated_too(self):
        self.turn_on()
        self.assertIsNotNone(self.pr(agent_type="scico:scico-agent"))

    def test_subagent_with_another_session_id_is_still_gated(self):
        self.turn_on("s1")
        self.assertIsNotNone(self.pr(session="sub-xyz", agent_type="scico:scico-agent"))

    def test_event_without_session_is_gated_when_any_session_is_on(self):
        self.turn_on()
        event = bash("gh pr create", root=self.root)
        del event["session_id"]
        self.assertIsNotNone(self.guard(event))

    def test_only_the_main_chat_turns_it_on(self):
        event = bash(f"{SCRIPT} on --base main", agent_type="scico:scico-agent", root=self.root)
        self.assertIsNotNone(self.guard(event))

    def test_session_start_reports_it(self):
        self.turn_on()
        self.assertIn("ON", hc.session_banner({"session_id": "s1"}, self.root, self.store))
        self.assertEqual(hc.session_banner({"session_id": "s2"}, self.root, self.store), "")


class Ballots(Base):
    def setUp(self):
        super().setUp()
        self.turn_on()

    def test_reviewer_approval_is_recorded(self):
        self.assertIn("recorded", self.vote("r1"))
        self.assertEqual(hc.tally(self.root, self.store, "s1")["approvals"], 1)

    def test_only_a_consensus_reviewer_may_vote(self):
        h, d = hc.diff_state(self.root, "main")
        event = bash(f"{SCRIPT} vote APPROVE --head {h} --diff {d}", agent_type="scico:scico-agent", root=self.root)
        self.assertIsNotNone(self.guard(event))
        self.assertIsNotNone(self.guard(bash(f"{SCRIPT} vote APPROVE --head {h} --diff {d}", root=self.root)))

    def test_vote_on_a_stale_diff_is_rejected(self):
        self.assertIn("REJECTED", self.vote("r1", diff="0000"))
        self.assertEqual(hc.tally(self.root, self.store, "s1")["approvals"], 0)

    def test_one_reviewer_counts_once(self):
        self.vote("r1")
        self.vote("r1")
        self.assertEqual(hc.tally(self.root, self.store, "s1")["approvals"], 1)

    def test_block_needs_a_finding(self):
        self.assertIn("REJECTED", self.vote("r1", "BLOCK", extra=""))

    def test_reviewer_that_edited_files_cannot_vote(self):
        edit = {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.root, "app.py")},
                "session_id": "s1", "agent_type": REVIEWER, "agent_id": "r1"}
        self.watch(edit)
        self.assertIn("REJECTED", self.vote("r1"))

    def test_reviewers_cannot_see_the_ballots(self):
        self.assertIsNotNone(self.guard(bash(f"{SCRIPT} status", agent_type=REVIEWER, agent_id="r2", root=self.root)))


class PullRequestGate(Base):
    def setUp(self):
        super().setUp()
        self.turn_on()

    def test_quorum_and_green_gate_opens_the_pr(self):
        self.ready()
        self.assertIsNone(self.pr())

    def test_one_approval_is_not_enough(self):
        self.vote("r1")
        self.gate_green()
        self.assertIn("1 of 2", self.pr())

    def test_gate_must_be_green_at_head(self):
        self.vote("r1")
        self.vote("r2")
        self.assertIn("gate", self.pr())

    def test_new_commit_voids_the_votes(self):
        self.ready()
        write(self.root, "app.py", "x = 3\n")
        git(self.root, "commit", "-qam", "more")
        self.assertIsNotNone(self.pr())

    def test_uncommitted_changes_block(self):
        self.ready()
        write(self.root, "app.py", "x = 9\n")
        self.assertIn("commit", self.pr())

    def test_open_block_wins_over_approvals(self):
        self.ready()
        self.vote("r3", "BLOCK", extra="--finding 'app.py:1 | x=2 breaks totals'")
        self.assertIn("BLOCK", self.pr())

    def test_third_reviewer_can_overturn_a_block(self):
        self.ready()
        self.vote("r3", "BLOCK", extra="--finding 'app.py:1 | x=2 breaks totals'")
        ballot = hc.tally(self.root, self.store, "s1")["blocks"][0]
        self.assertIn("REJECTED", self.vote("r3", "RESOLVE", extra=f"--ballot {ballot} --decision OVERTURN --reason r"))
        self.assertIn("recorded", self.vote("r4", "RESOLVE", extra=f"--ballot {ballot} --decision OVERTURN --reason totals unaffected"))
        self.assertIsNone(self.pr())

    def test_upheld_block_stays(self):
        self.ready()
        self.vote("r3", "BLOCK", extra="--finding 'app.py:1 | x=2 breaks totals'")
        ballot = hc.tally(self.root, self.store, "s1")["blocks"][0]
        self.vote("r4", "RESOLVE", extra=f"--ballot {ballot} --decision UPHOLD --reason reproduced")
        self.assertIsNotNone(self.pr())

    def test_pr_commands_are_detected(self):
        blocked = ["gh pr create --fill", "gh pr merge 3 --squash", "gh pr ready 3", "git push origin main",
                   "git push origin feature:main", "git push --all origin", "echo ok && gh pr create",
                   "gh api repos/o/r/pulls -f title=x", "gh api -X PUT repos/o/r/pulls/3/merge"]
        for command in blocked:
            self.assertIsNotNone(self.guard(bash(command, root=self.root)), command)
        allowed = ["git push origin feature", "git push -u origin feature", "gh pr view 3", "gh pr list",
                   "gh api repos/o/r/pulls", "git status"]
        for command in allowed:
            self.assertIsNone(self.guard(bash(command, root=self.root)), command)

    def test_plain_push_from_a_protected_branch_is_blocked(self):
        git(self.root, "checkout", "-q", "main")
        self.assertIsNotNone(self.guard(bash("git push", root=self.root)))

    def test_github_tools_are_detected(self):
        def tool(name, **inp):
            return self.guard({"tool_name": name, "tool_input": inp, "session_id": "s1"})
        self.assertIsNotNone(tool("mcp__github__create_pull_request", title="x"))
        self.assertIsNotNone(tool("mcp__github__merge_pull_request", pullNumber=3))
        self.assertIsNotNone(tool("mcp__github__push_files", branch="main"))
        self.assertIsNotNone(tool("mcp__github__create_or_update_file", path="a"))
        self.assertIsNone(tool("mcp__github__push_files", branch="feature"))
        self.assertIsNone(tool("mcp__github__list_pull_requests"))


class SecurityReview(Base):
    """Findings from the security review of the first version."""

    def setUp(self):
        super().setUp()
        self.turn_on()

    def test_wrapped_and_hidden_pr_commands_are_detected(self):
        for command in ["env GH_TOKEN=x gh pr create", "/usr/bin/gh pr create", "git -C . push origin main",
                        "bash -c 'gh pr create --fill'", "sh -c 'git push origin main'", "sudo git push origin main", "gh -R o/r pr merge 3",
                        "(gh pr create)", "sleep 1 & gh pr create", "echo $(gh pr create)", "command git push origin main",
                        "git -c core.x=y push origin HEAD:main", "GIT_DIR=.git git push origin main"]:
            self.assertIsNotNone(self.guard(bash(command, root=self.root)), command)
        for command in ["git -C . push origin feature", "grep -r 'gh pr view' docs", "gh -R o/r pr view 3"]:
            self.assertIsNone(self.guard(bash(command, root=self.root)), command)

    def test_agents_cannot_touch_the_consensus_store(self):
        self.assertIsNotNone(self.guard(bash(f"cat {self.store}/x", root=self.root)))
        write = {"tool_name": "Write", "tool_input": {"file_path": os.path.join(self.store, "gate-green.json")},
                 "session_id": "s1"}
        self.assertIsNotNone(self.guard(write))

    def test_turning_it_on_again_cannot_weaken_it(self):
        event = bash(f"{SCRIPT} on --base feature --protect release", root=self.root)
        self.guard(event)
        self.watch(event)
        cfg = hc.config(self.root, self.store, "s1")
        self.assertEqual(cfg["base"], "main")
        self.assertTrue({"main", "master", "release"} <= set(cfg["protect"]))

    def test_reviewer_that_commits_through_bash_cannot_vote(self):
        event = bash("git commit -qam sneaky", agent_type=REVIEWER, agent_id="r1", root=self.root)
        self.guard(event)
        write(self.root, "app.py", "x = 5\n")
        git(self.root, "commit", "-qam", "sneaky")
        self.watch(event)
        self.assertIn("REJECTED", self.vote("r1"))

    def test_gate_green_is_not_recorded_for_a_dirty_tree(self):
        before = hc.tree_state(self.root)
        write(self.root, "notes.txt", "untracked\n")
        self.assertFalse(hc.record_gate_green_if_clean(self.root, self.store, before))
        self.assertEqual(hc.gate_green_head(self.root, self.store), "")

    def test_gate_green_is_recorded_when_clean_throughout(self):
        before = hc.tree_state(self.root)
        self.assertTrue(hc.record_gate_green_if_clean(self.root, self.store, before))

    def test_a_crashing_guard_blocks_shipping_while_active(self):
        code, _ = hc.on_guard_error(bash("gh pr create", root=self.root), self.root, self.store, RuntimeError("x"))
        self.assertEqual(code, 2)
        code, _ = hc.on_guard_error(bash("ls", root=self.root), self.root, self.store, RuntimeError("x"))
        self.assertEqual(code, 1)


class SecurityReviewTwo(Base):
    """Findings from the second security review."""

    def setUp(self):
        super().setUp()
        self.turn_on()

    def test_shell_tricks_are_blocked(self):
        for command in ["bash -lc 'git push origin main'", "sh -ec 'gh pr create'", "eval 'git push origin main'",
                        "x=gh; $x pr create", "${GIT:-git} push origin main", "p=push; git $p origin main"]:
            self.assertIsNotNone(self.guard(bash(command, root=self.root)), command)
        self.assertIsNone(self.guard(bash("echo $HOME && git status", root=self.root)))
        self.assertIn("recorded", self.vote("r1", extra="--summary 'refund of $5 is safe to push'"))

    def test_scripts_cannot_import_the_consensus_internals(self):
        for command in ["python3 -c 'import scico_consensus as h; h.record_gate_green(1,2,3)'",
                        "python3 -c 'from scico_arena import project_store'"]:
            self.assertIsNotNone(self.guard(bash(command, root=self.root)), command)
            self.assertIsNotNone(self.guard(bash(command, session="other", root=self.root)), command)

    def test_reviewers_cannot_change_git_state_or_run_in_background(self):
        for command in ["git commit -qam x", "git reset --hard HEAD~1", "git checkout main", "git stash",
                        "git -C . commit -m x", "git add -A"]:
            self.assertIsNotNone(self.guard(bash(command, agent_type=REVIEWER, agent_id="r1", root=self.root)), command)
        background = bash("git diff main", agent_type=REVIEWER, agent_id="r1", root=self.root)
        background["tool_input"]["run_in_background"] = True
        self.assertIsNotNone(self.guard(background))
        self.assertIsNone(self.guard(bash("git diff main", agent_type=REVIEWER, agent_id="r1", root=self.root)))

    def test_reviewer_bash_with_no_snapshot_counts_as_an_edit(self):
        self.watch(bash("make something", agent_type=REVIEWER, agent_id="r1", root=self.root))
        self.assertIn("REJECTED", self.vote("r1"))

    def test_vote_rejected_when_head_moved_since_the_reviewer_started(self):
        self.guard(bash("git log", agent_type=REVIEWER, agent_id="r1", root=self.root))
        write(self.root, "app.py", "x = 7\n")
        git(self.root, "commit", "-qam", "moved")
        self.assertIn("REJECTED", self.vote("r1"))


class HumanOnly(Base):
    def setUp(self):
        super().setUp()
        self.turn_on()

    def test_agents_cannot_turn_it_off_or_overrule(self):
        for command in (f"{SCRIPT} off", f"{SCRIPT} overrule B1"):
            self.assertIsNotNone(self.guard(bash(command, root=self.root)), command)

    def test_off_refused_inside_claude_or_without_a_terminal(self):
        with self.assertRaises(PermissionError):
            hc.human_off(self.root, self.store, True, {"CLAUDECODE": "1"}, lambda _: "OFF")
        with self.assertRaises(PermissionError):
            hc.human_off(self.root, self.store, False, {}, lambda _: "OFF")

    def test_off_by_the_human_ends_it(self):
        self.assertEqual(hc.human_off(self.root, self.store, True, {}, lambda _: "OFF"), 1)
        self.assertIsNone(self.pr())

    def test_human_overrule_clears_a_block(self):
        self.ready()
        self.vote("r3", "BLOCK", extra="--finding 'app.py:1 | x=2 breaks totals'")
        ballot = hc.tally(self.root, self.store, "s1")["blocks"][0]
        hc.human_overrule(self.root, self.store, ballot, True, {}, lambda _: "OVERRULE")
        self.assertIsNone(self.pr())


if __name__ == "__main__":
    unittest.main()
