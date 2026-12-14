import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SkillIndexTest(unittest.TestCase):
    def test_every_skill_is_indexed_once_and_scico_mode_is_first(self):
        text = (ROOT / "skills" / "INDEX.md").read_text()
        indexed = re.findall(r"`([a-z0-9-]+)`", text)
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertEqual(skills - set(indexed), set(), "skills missing from INDEX.md")
        self.assertEqual(set(indexed) - skills, set(), "INDEX.md names unknown skills")
        self.assertEqual(indexed[0], "scico-mode")

    def test_hook_prints_the_index(self):
        out = subprocess.run([str(ROOT / "hooks" / "skill-index.sh")], input="{}", capture_output=True,
                             text=True, env={"CLAUDE_PLUGIN_ROOT": str(ROOT), "PATH": "/usr/bin:/bin"})
        self.assertEqual(out.returncode, 0)
        self.assertLess(out.stdout.index("scico-mode"), out.stdout.index("tdd"))


if __name__ == "__main__":
    unittest.main()
