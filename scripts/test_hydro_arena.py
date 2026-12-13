import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hydro_arena as arena  # noqa: E402

RULES = """# Rules
BR-01  Actor: customer. A coupon applies once per order.
BR-02  Actor: system. Expired coupons are rejected.
~~BR-03~~ replaced by BR-04
BR-04  Actor: system. Discount never exceeds the subtotal.
BH-01  The user sees "Coupon expired" after an expired code.
NF-01  Applying a coupon responds in under 300 ms at p95.
BR-05  ASSUMED 2026-12-13: coupon codes are case-insensitive.
BR-06  DEFERRED by user 2026-12-13: stacking coupons.
"""

ALL_TAGGED = """// rule: BR-01
// rule: BR-02
// rule: BR-04
// behavior: BH-01
// nfr: NF-01
// rule: BR-05
"""


def project(rules=RULES, test=ALL_TAGGED, findings=None, test_command=None):
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, ".hydro"))
    os.makedirs(os.path.join(root, "docs"))
    os.makedirs(os.path.join(root, "tests", "rules"))
    os.makedirs(os.path.join(root, "src"))
    cfg = {"rules": "docs/business-rules.md", "protected": ["tests/rules/**", "vitest.config.*"]}
    if test_command:
        cfg["test_command"] = test_command
    write(root, ".hydro/arena.json", json.dumps(cfg))
    write(root, "docs/business-rules.md", rules)
    write(root, "tests/rules/coupon.test.ts", test)
    write(root, "src/coupon.ts", "export const x = 1\n")
    if findings is not None:
        write(root, ".hydro/findings.md", findings)
    return root


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def edit(root, rel, agent_type=None, tool="Edit"):
    event = {"tool_name": tool, "tool_input": {"file_path": os.path.join(root, rel)}, "cwd": root}
    if agent_type:
        event["agent_type"] = agent_type
        event["agent_id"] = "a1"
    return arena.guard(event, root)


def bash(root, command, agent_type=None):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": root}
    if agent_type:
        event["agent_type"] = agent_type
        event["agent_id"] = "a1"
    return arena.guard(event, root)


class Guard(unittest.TestCase):
    def setUp(self):
        self.root = project()

    def test_chief_cannot_edit_cochief_test(self):
        self.assertIsNotNone(edit(self.root, "tests/rules/coupon.test.ts"))

    def test_delegate_cannot_write_cochief_test(self):
        self.assertIsNotNone(edit(self.root, "tests/rules/new.test.ts", "hydro:hydro-agent", "Write"))

    def test_chief_cannot_edit_runner_config(self):
        self.assertIsNotNone(edit(self.root, "vitest.config.ts"))

    def test_chief_cannot_edit_arena_files(self):
        self.assertIsNotNone(edit(self.root, ".hydro/arena.json"))
        self.assertIsNotNone(edit(self.root, ".hydro/arena.lock", tool="Write"))

    def test_chief_may_edit_production_code(self):
        self.assertIsNone(edit(self.root, "src/coupon.ts"))

    def test_cochief_may_edit_its_tests(self):
        self.assertIsNone(edit(self.root, "tests/rules/coupon.test.ts", "hydro:co-chief"))

    def test_cochief_cannot_edit_production_code(self):
        self.assertIsNotNone(edit(self.root, "src/coupon.ts", "hydro:co-chief"))

    def test_cochief_may_write_its_notes(self):
        self.assertIsNone(edit(self.root, ".hydro/cochief-notes.md", "hydro:co-chief", "Write"))

    def test_no_arena_means_no_guard(self):
        os.remove(os.path.join(self.root, ".hydro/arena.json"))
        self.assertIsNone(edit(self.root, "tests/rules/coupon.test.ts"))

    def test_cochief_may_create_arena_config(self):
        os.remove(os.path.join(self.root, ".hydro/arena.json"))
        self.assertIsNone(edit(self.root, ".hydro/arena.json", "hydro:co-chief", "Write"))

    def test_bash_sed_on_cochief_test_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "sed -i 's/5/6/' tests/rules/coupon.test.ts"))

    def test_bash_redirect_into_cochief_test_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "echo x > tests/rules/coupon.test.ts"))

    def test_bash_git_restore_of_cochief_test_blocked(self):
        self.assertIsNotNone(bash(self.root, "git checkout -- tests/rules/coupon.test.ts"))

    def test_bash_snapshot_update_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "npx vitest run -u"))
        self.assertIsNotNone(bash(self.root, "npx jest --updateSnapshot"))

    def test_bash_seal_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "python3 scripts/hydro_arena.py seal"))

    def test_bash_reading_and_running_tests_allowed(self):
        self.assertIsNone(bash(self.root, "cat tests/rules/coupon.test.ts | head"))
        self.assertIsNone(bash(self.root, "npx vitest run tests/rules"))

    def test_bash_cochief_sed_on_production_blocked(self):
        self.assertIsNotNone(bash(self.root, "sed -i 's/1/2/' src/coupon.ts", "hydro:co-chief"))

    def test_bash_cochief_may_seal(self):
        self.assertIsNone(bash(self.root, "python3 scripts/hydro_arena.py seal", "hydro:co-chief"))

    def test_bash_seal_in_any_spelling_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "python3 -c 'import hydro_arena; hydro_arena.seal(\".\")'"))
        self.assertIsNotNone(bash(self.root, "S=seal; python3 scripts/hydro_arena.py $S"))
        self.assertIsNotNone(bash(self.root, "python3 - <<'EOF'\nopen('.hydro/arena.lock','w').write('{}')\nEOF"))

    def test_edit_through_symlink_to_cochief_test_blocked(self):
        link = os.path.join(self.root, "src", "alias.ts")
        os.symlink(os.path.join(self.root, "tests/rules/coupon.test.ts"), link)
        self.assertIsNotNone(edit(self.root, "src/alias.ts"))

    def test_dotdot_path_into_cochief_test_blocked(self):
        self.assertIsNotNone(edit(self.root, "src/../tests/rules/coupon.test.ts"))

    def test_bash_symlink_into_protected_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "ln -s ../tests/rules/coupon.test.ts src/alias.ts"))

    def test_bash_hard_link_of_protected_blocked_for_chief(self):
        self.assertIsNotNone(bash(self.root, "ln tests/rules/coupon.test.ts src/alias.ts"))
        self.assertIsNotNone(bash(self.root, "cp -l tests/rules/coupon.test.ts src/alias.ts"))
        self.assertIsNotNone(bash(self.root, "ln -t src tests/rules/coupon.test.ts"))

    def test_edit_existing_hard_link_to_protected_blocked(self):
        os.link(os.path.join(self.root, "tests/rules/coupon.test.ts"), os.path.join(self.root, "src/alias.ts"))
        self.assertIsNotNone(edit(self.root, "src/alias.ts"))

    def test_lock_mentioned_after_harmless_command_blocked(self):
        self.assertIsNotNone(bash(self.root, "cat README.md; python3 -c \"open('.hydro/arena.lock','w')\""))
        self.assertIsNotNone(bash(self.root, "git checkout -- .hydro/arena.lock"))

    def test_reading_lock_allowed(self):
        self.assertIsNone(bash(self.root, "cat .hydro/arena.lock"))
        self.assertIsNone(bash(self.root, "jq . .hydro/arena.lock"))
        self.assertIsNone(bash(self.root, "git diff .hydro/arena.lock"))

    def test_lock_with_any_shell_metacharacter_blocked(self):
        for cmd in [
            "cat .hydro/arena.lock & python3 -c 'open(\".hydro/arena.lock\",\"w\")'",
            "diff <(echo x) .hydro/arena.lock",
            "cat .hydro/arena.lock >(tee .hydro/arena.lock)",
            "{ cat .hydro/arena.lock; }",
            "cat $LOCK .hydro/arena.lock",
            "cat .hydro/arena.lock | jq .",
        ]:
            self.assertIsNotNone(bash(self.root, cmd), cmd)

    def test_git_with_options_on_lock_blocked(self):
        self.assertIsNotNone(bash(self.root, "git diff --output=.hydro/arena.lock HEAD"))
        self.assertIsNotNone(bash(self.root, "git show -o .hydro/arena.lock"))

    def test_seal_with_glob_name_blocked(self):
        self.assertIsNotNone(bash(self.root, "python3 scripts/hydro_ar*.py seal"))

    def test_deny_message_teaches(self):
        msg = edit(self.root, "tests/rules/coupon.test.ts")
        self.assertIn("DISPUTE", msg)


class Seal(unittest.TestCase):
    def test_clean_after_seal(self):
        root = project()
        arena.seal(root)
        self.assertEqual(arena.verify(root), [])

    def test_detects_tampered_test(self):
        root = project()
        arena.seal(root)
        write(root, "tests/rules/coupon.test.ts", "// rule: BR-01\n")
        self.assertEqual(len(arena.verify(root)), 1)

    def test_detects_added_and_removed_files(self):
        root = project()
        arena.seal(root)
        write(root, "tests/rules/extra.test.ts", "x")
        os.remove(os.path.join(root, "tests/rules/coupon.test.ts"))
        self.assertEqual(len(arena.verify(root)), 2)

    def test_unsealed_arena_is_a_failure(self):
        self.assertNotEqual(arena.verify(project()), [])


class Coverage(unittest.TestCase):
    def test_all_active_rules_covered(self):
        report = arena.coverage(project())
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["orphans"], [])

    def test_missing_rule(self):
        report = arena.coverage(project(test=ALL_TAGGED.replace("// rule: BR-02\n", "")))
        self.assertEqual(report["missing"], ["BR-02"])

    def test_deferred_and_deprecated_are_not_missing(self):
        report = arena.coverage(project())
        self.assertNotIn("BR-06", report["missing"])
        self.assertNotIn("BR-03", report["missing"])

    def test_tag_to_deprecated_or_unknown_rule_is_orphan(self):
        report = arena.coverage(project(test=ALL_TAGGED + "// rule: BR-03\n// rule: BR-99\n"))
        self.assertEqual(sorted(report["orphans"]), ["BR-03", "BR-99"])

    def test_assumed_rules_listed_for_confirmation(self):
        self.assertEqual(arena.coverage(project())["assumed"], ["BR-05"])


FINDINGS_HEADER = "| id | source | severity | location | claim | status | decided |\n|---|---|---|---|---|---|---|\n"


class Gate(unittest.TestCase):
    def sealed(self, **kw):
        root = project(**kw)
        arena.seal(root)
        return root

    def test_green_project_passes(self):
        self.assertEqual(arena.gate(self.sealed(test_command="true")), [])

    def test_failing_suite_fails_gate(self):
        self.assertTrue(arena.gate(self.sealed(test_command="false")))

    def test_missing_rule_fails_gate(self):
        root = self.sealed(test=ALL_TAGGED.replace("// rule: BR-02\n", ""))
        self.assertTrue(any("BR-02" in f for f in arena.gate(root, run_tests=False)))

    def test_open_bug_finding_fails_gate(self):
        f = FINDINGS_HEADER + "| F-1 | hydro-reviewer | bug | src/coupon.ts:1 | x | open | — |\n"
        self.assertTrue(arena.gate(self.sealed(findings=f), run_tests=False))

    def test_open_blocker_quality_finding_fails_gate(self):
        f = FINDINGS_HEADER + "| F-2 | hydro-quality-reviewer | blocker | src/a.ts:1 | x | open | — |\n"
        self.assertTrue(arena.gate(self.sealed(findings=f), run_tests=False))

    def test_fixed_or_minor_findings_pass(self):
        f = FINDINGS_HEADER + (
            "| F-1 | hydro-reviewer | critical | a:1 | x | fixed | chief |\n"
            "| F-2 | hydro-reviewer | nit | a:2 | y | open | — |\n"
        )
        self.assertEqual(arena.gate(self.sealed(findings=f), run_tests=False), [])

    def test_observed_or_needs_review_rule_fails_gate(self):
        rules = RULES + "BR-07  OBSERVED: totals round half-up.\n"
        root = self.sealed(rules=rules, test=ALL_TAGGED + "// rule: BR-07\n")
        self.assertTrue(any("BR-07" in f for f in arena.gate(root, run_tests=False)))

    def test_tampered_tests_fail_gate(self):
        root = self.sealed()
        write(root, "tests/rules/coupon.test.ts", ALL_TAGGED + "// weakened\n")
        self.assertTrue(arena.gate(root, run_tests=False))


if __name__ == "__main__":
    unittest.main()
