import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scico_mode as sm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = "python3 /plugin/scripts/scico_mode.py"


def bash(command, session="s1", agent_id=None):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "session_id": session}
    if agent_id:
        event["agent_id"] = agent_id
        event["agent_type"] = "scico:scico-agent"
    return event


class ModeMemory(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def add_rule(self, row):
        with open(os.path.join(self.root, sm.LEDGER_FILE), "a") as f:
            f.write(row + "\n")

    def test_captain_turns_it_on_and_the_ledger_is_created(self):
        self.assertIn("ON", sm.watch(bash(f"{SCRIPT} on"), self.root))
        self.assertTrue(sm.is_on(self.root, "s1"))
        self.assertIn("| id | said (verbatim)", sm.ledger(self.root))

    def test_a_subagent_cannot_turn_it_on(self):
        self.assertIsNone(sm.watch(bash(f"{SCRIPT} on", agent_id="a1"), self.root))
        self.assertFalse(sm.is_on(self.root, "s1"))

    def test_typing_the_slash_command_turns_it_on_without_any_tool_call(self):
        out = sm.prompt({"session_id": "s1", "prompt": "/scico-mode build a refund flow"}, self.root)
        self.assertTrue(sm.is_on(self.root, "s1"))
        self.assertIn("You are Captain", out)
        sm.prompt({"session_id": "s2", "prompt": "/scico:scico-mode"}, self.root)
        self.assertTrue(sm.is_on(self.root, "s2"))

    def test_every_prompt_is_reminded_while_on_and_never_when_off(self):
        self.assertEqual(sm.prompt({"session_id": "s1", "prompt": "hello"}, self.root), "")
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.add_rule("| U-01 | \"prices are in cents\" | business | active | - |")
        out = sm.prompt({"session_id": "s1", "prompt": "next: pricing"}, self.root)
        self.assertIn(sm.LEDGER_FILE, out)
        self.assertIn("1 rules", out)

    def test_stop_scico_turns_it_off(self):
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.assertIn("OFF", sm.prompt({"session_id": "s1", "prompt": "stop scico please"}, self.root))
        self.assertFalse(sm.is_on(self.root, "s1"))
        self.assertEqual(sm.prompt({"session_id": "s1", "prompt": "hi"}, self.root), "")

    def test_after_compaction_the_mode_and_every_rule_come_back(self):
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.add_rule("| U-01 | \"never use npm, use pnpm\" | working | active | - |")
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertIn("SCICO MODE IS ON", out)
        self.assertIn("never use npm, use pnpm", out)

    def test_after_compaction_the_scico_index_comes_back_when_the_folder_exists(self):
        sm.set_mode(self.root, "s1", True)
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertNotIn("decided truth", out)
        os.makedirs(os.path.join(self.root, "scico"))
        with open(os.path.join(self.root, sm.INDEX_FILE), "w") as f:
            f.write("# Scico index\n| business/members.md | BR-01..BR-07 | 7 |\n")
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertIn("decided truth", out)
        self.assertIn("BR-01..BR-07", out)

    def test_a_long_scico_index_is_capped(self):
        sm.set_mode(self.root, "s1", True)
        os.makedirs(os.path.join(self.root, "scico"))
        with open(os.path.join(self.root, sm.INDEX_FILE), "w") as f:
            f.write("\n".join(f"| row {i} |" for i in range(sm.INDEX_LINES + 30)))
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertIn(f"truncated at {sm.INDEX_LINES} lines", out)
        self.assertNotIn(f"row {sm.INDEX_LINES + 5} ", out)

    def test_superseded_rows_are_not_restored_but_counted(self):
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.add_rule("| U-01 | \"30-day trial\" | business | superseded by U-02 | - |")
        self.add_rule("| U-02 | \"trials are 14 days\" | business | active | BR-12 |")
        self.add_rule("| U-03 | \"use pnpm\" | working | promoted BR-13 | - |")
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertNotIn("30-day trial", out)
        self.assertIn("trials are 14 days", out)
        self.assertIn("use pnpm", out)
        self.assertIn("1 superseded rows hidden", out)

    def test_a_ledger_with_nothing_superseded_has_no_hidden_note(self):
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.add_rule("| U-01 | \"use pnpm\" | working | active | - |")
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertNotIn("superseded rows hidden", out)

    def test_a_long_ledger_is_capped_and_points_to_the_file(self):
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        for i in range(sm.LEDGER_LINES + 5):
            self.add_rule(f"| U-{i:03} | \"rule {i}\" | working | active | - |")
        out = sm.session_start({"session_id": "s1", "source": "compact"}, self.root)
        self.assertIn("truncated", out)

    def test_a_new_session_is_told_but_not_switched_on(self):
        sm.watch(bash(f"{SCRIPT} on", session="old"), self.root)
        out = sm.session_start({"session_id": "new", "source": "startup"}, self.root)
        self.assertIn("earlier session", out)
        self.assertFalse(sm.is_on(self.root, "new"))
        self.assertEqual(sm.session_start({"session_id": "new", "source": "compact"}, self.root), "")

    def test_old_sessions_are_pruned(self):
        sm.set_mode(self.root, "ancient", True, now=0)
        sm.set_mode(self.root, "s1", True, now=sm.STALE_SECONDS + 1)
        self.assertNotIn("ancient", sm.load(self.root)["sessions"])

    def test_an_existing_ledger_is_never_overwritten(self):
        os.makedirs(os.path.join(self.root, ".scico"))
        self.add_rule("| U-01 | \"keep me\" | working | active | - |")
        sm.watch(bash(f"{SCRIPT} on"), self.root)
        self.assertIn("keep me", sm.ledger(self.root))

    def test_a_corrupt_mode_file_reads_as_off(self):
        os.makedirs(os.path.join(self.root, ".scico"))
        with open(os.path.join(self.root, sm.MODE_FILE), "w") as f:
            f.write("{not json")
        self.assertFalse(sm.is_on(self.root, "s1"))

    def test_hook_entry_points_through_stdin(self):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": self.root}
        run = lambda cmd, event: subprocess.run(  # noqa: E731
            [sys.executable, os.path.join(HERE, "scico_mode.py"), cmd], input=json.dumps(event),
            capture_output=True, text=True, env=env)
        on = run("watch", bash(f"{SCRIPT} on"))
        self.assertEqual(on.returncode, 2)
        self.assertIn("ON", on.stderr)
        self.assertIn("Captain", run("prompt", {"session_id": "s1", "prompt": "x"}).stdout)
        self.assertIn("SCICO MODE IS ON", run("session-start", {"session_id": "s1", "source": "compact"}).stdout)
        self.assertEqual(run("prompt", {"garbage": True}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
