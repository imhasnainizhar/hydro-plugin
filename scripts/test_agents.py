import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scico_mode as sm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
READ_ONLY_REVIEWERS = ("scico-reviewer", "scico-quality-reviewer", "gray-hunter")


def frontmatter(path):
    return re.match(r"---\n(.*?)\n---\n", path.read_text(), re.S).group(1)


class AgentTools(unittest.TestCase):
    def test_read_only_reviewers_have_no_shell(self):
        for name in READ_ONLY_REVIEWERS:
            tools = re.search(r"^tools: (.*)$", frontmatter(ROOT / "agents" / f"{name}.md"), re.M).group(1)
            self.assertNotIn("Bash", tools, f"{name} could write files through a program the report guard cannot see")

    def test_every_agent_starts_high_on_its_default_model(self):
        for path in (ROOT / "agents").glob("*.md"):
            fm = frontmatter(path)
            want = "claude-haiku-5-5" if path.stem == "explorer" else "claude-sonnet-5-5"
            self.assertIn(f"model: {want}", fm, path.name)
            self.assertIn("effort: high", fm, path.name)


class CaptainCard(unittest.TestCase):
    def test_compaction_banner_carries_the_card_and_no_skill_reload(self):
        root = tempfile.mkdtemp()
        out = sm.restore_banner(root, "compact")
        self.assertIn("CAPTAIN CARD", out)
        self.assertNotIn("Invoke the scico-mode skill again", out)

    def test_the_card_stays_small(self):
        self.assertLess(len(sm.CAPTAIN_CARD), 1800)

    def test_the_core_skill_stays_small_and_phases_live_in_a_reference(self):
        self.assertLess((ROOT / "skills" / "scico-mode" / "SKILL.md").stat().st_size, 9000)
        self.assertTrue((ROOT / "skills" / "scico-mode" / "references" / "phases.md").is_file())


if __name__ == "__main__":
    unittest.main()
