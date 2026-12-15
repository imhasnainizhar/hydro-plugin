import json
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scico_arena as arena  # noqa: E402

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

ALL_TAGGED = """// rule: BR-01 catches: a coupon applied twice in one order
// rule: BR-02 catches: an expired coupon accepted on its last day
// rule: BR-04 catches: a discount larger than the subtotal
// behavior: BH-01 catches: the expired message never shown
// nfr: NF-01 catches: coupon lookup slower than 300 ms
// rule: BR-05 catches: a lowercase code rejected as unknown
"""


def without(text, *needles):
    return "".join(line for line in text.splitlines(True) if not any(n in line for n in needles))


def project(rules=RULES, test=ALL_TAGGED, findings=None, test_command=None):
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, ".scico"))
    os.makedirs(os.path.join(root, "docs"))
    os.makedirs(os.path.join(root, "tests", "rules"))
    os.makedirs(os.path.join(root, "src"))
    cfg = {"protected": ["tests/rules/**", "vitest.config.*"]}
    if test_command:
        cfg["test_command"] = test_command
    write(root, ".scico/arena.json", json.dumps(cfg))
    write(root, "scico/business/rules.md", rules)
    write(root, "tests/rules/coupon.test.ts", test)
    write(root, "src/coupon.ts", "export const x = 1\n")
    if findings is not None:
        write(root, ".scico/findings.md", findings)
    import scico_docs
    scico_docs.write(root)  # the generated index and trace, as the docs hook keeps them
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


def ask(root, agent_type=None):
    event = {"tool_name": "AskUserQuestion", "tool_input": {"questions": []}, "cwd": root}
    if agent_type:
        event["agent_type"] = agent_type
        event["agent_id"] = "a1"
    return arena.guard(event, root)


class Guard(unittest.TestCase):
    def setUp(self):
        self.root = project()

    def test_scico_subagents_never_prompt_the_user(self):
        for agent in ("scico:scico-agent", "scico-agent", "scico:arbiter", "scico:scico-reviewer", "gray-hunter"):
            self.assertIn("TEST-CHANGE", ask(self.root, agent), agent)

    def test_captain_and_foreign_agents_may_prompt_the_user(self):
        self.assertIsNone(ask(self.root))
        self.assertIsNone(ask(self.root, "general-purpose"))

    def test_the_prompt_ban_holds_before_the_arena_exists(self):
        bare = tempfile.mkdtemp()
        os.makedirs(os.path.join(bare, ".scico"))
        self.assertIsNotNone(ask(bare, "scico:scico-agent"))

    def test_outside_a_scico_project_nothing_is_banned(self):
        self.assertIsNone(ask(tempfile.mkdtemp(), "scico:scico-reviewer"))

    def test_reviewers_may_write_only_under_reports(self):
        for agent in ("scico:scico-reviewer", "scico:scico-quality-reviewer", "gray-hunter"):
            self.assertIsNone(edit(self.root, ".scico/reports/review.md", agent, "Write"), agent)
            self.assertIn("reports", edit(self.root, "src/coupon.ts", agent, "Edit"), agent)
            self.assertIn("reports", edit(self.root, "notes.md", agent, "Write"), agent)

    def test_a_reviewer_cannot_redirect_a_write_outside_reports(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "echo x > src/coupon.ts"}, "cwd": self.root,
                 "agent_type": "scico:scico-reviewer", "agent_id": "r1"}
        self.assertIn("reports", arena.guard(event, self.root))
        event["tool_input"]["command"] = "git diff > .scico/reports/mine.md"
        self.assertIsNone(arena.guard(event, self.root))

    def test_scico_agents_are_not_limited_to_reports(self):
        self.assertIsNone(edit(self.root, "src/coupon.ts", "scico:scico-agent", "Edit"))

    def test_captain_cannot_edit_arbiter_test(self):
        self.assertIsNotNone(edit(self.root, "tests/rules/coupon.test.ts"))

    def test_delegate_cannot_write_arbiter_test(self):
        self.assertIsNotNone(edit(self.root, "tests/rules/new.test.ts", "scico:scico-agent", "Write"))

    def test_captain_cannot_edit_runner_config(self):
        self.assertIsNotNone(edit(self.root, "vitest.config.ts"))

    def test_captain_cannot_edit_arena_files(self):
        self.assertIsNotNone(edit(self.root, ".scico/arena.json"))
        self.assertIsNotNone(edit(self.root, ".scico/arena.lock", tool="Write"))

    def test_captain_may_edit_production_code(self):
        self.assertIsNone(edit(self.root, "src/coupon.ts"))

    def test_arbiter_may_edit_its_tests(self):
        self.assertIsNone(edit(self.root, "tests/rules/coupon.test.ts", "scico:arbiter"))

    def test_arbiter_cannot_edit_production_code(self):
        self.assertIsNotNone(edit(self.root, "src/coupon.ts", "scico:arbiter"))

    def test_arbiter_may_write_its_notes(self):
        self.assertIsNone(edit(self.root, ".scico/arbiter-notes.md", "scico:arbiter", "Write"))

    def test_no_arena_means_no_guard(self):
        os.remove(os.path.join(self.root, ".scico/arena.json"))
        self.assertIsNone(edit(self.root, "tests/rules/coupon.test.ts"))

    def test_arbiter_may_create_arena_config(self):
        os.remove(os.path.join(self.root, ".scico/arena.json"))
        self.assertIsNone(edit(self.root, ".scico/arena.json", "scico:arbiter", "Write"))

    def test_bash_sed_on_arbiter_test_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "sed -i 's/5/6/' tests/rules/coupon.test.ts"))

    def test_bash_redirect_into_arbiter_test_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "echo x > tests/rules/coupon.test.ts"))

    def test_bash_git_restore_of_arbiter_test_blocked(self):
        self.assertIsNotNone(bash(self.root, "git checkout -- tests/rules/coupon.test.ts"))

    def test_bash_snapshot_update_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "npx vitest run -u"))
        self.assertIsNotNone(bash(self.root, "npx jest --updateSnapshot"))

    def test_bash_seal_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "python3 scripts/scico_arena.py seal"))

    def test_bash_reading_and_running_tests_allowed(self):
        self.assertIsNone(bash(self.root, "cat tests/rules/coupon.test.ts | head"))
        self.assertIsNone(bash(self.root, "npx vitest run tests/rules"))

    def test_bash_arbiter_sed_on_production_blocked(self):
        self.assertIsNotNone(bash(self.root, "sed -i 's/1/2/' src/coupon.ts", "scico:arbiter"))

    def test_bash_arbiter_may_seal(self):
        self.assertIsNone(bash(self.root, "python3 scripts/scico_arena.py seal", "scico:arbiter"))

    def test_bash_seal_in_any_spelling_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "python3 -c 'import scico_arena; scico_arena.seal(\".\")'"))
        self.assertIsNotNone(bash(self.root, "S=seal; python3 scripts/scico_arena.py $S"))
        self.assertIsNotNone(bash(self.root, "python3 - <<'EOF'\nopen('.scico/arena.lock','w').write('{}')\nEOF"))

    def test_edit_through_symlink_to_arbiter_test_blocked(self):
        link = os.path.join(self.root, "src", "alias.ts")
        os.symlink(os.path.join(self.root, "tests/rules/coupon.test.ts"), link)
        self.assertIsNotNone(edit(self.root, "src/alias.ts"))

    def test_dotdot_path_into_arbiter_test_blocked(self):
        self.assertIsNotNone(edit(self.root, "src/../tests/rules/coupon.test.ts"))

    def test_bash_symlink_into_protected_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "ln -s ../tests/rules/coupon.test.ts src/alias.ts"))

    def test_bash_hard_link_of_protected_blocked_for_captain(self):
        self.assertIsNotNone(bash(self.root, "ln tests/rules/coupon.test.ts src/alias.ts"))
        self.assertIsNotNone(bash(self.root, "cp -l tests/rules/coupon.test.ts src/alias.ts"))
        self.assertIsNotNone(bash(self.root, "ln -t src tests/rules/coupon.test.ts"))

    def test_edit_existing_hard_link_to_protected_blocked(self):
        os.link(os.path.join(self.root, "tests/rules/coupon.test.ts"), os.path.join(self.root, "src/alias.ts"))
        self.assertIsNotNone(edit(self.root, "src/alias.ts"))

    def test_lock_mentioned_after_harmless_command_blocked(self):
        self.assertIsNotNone(bash(self.root, "cat README.md; python3 -c \"open('.scico/arena.lock','w')\""))
        self.assertIsNotNone(bash(self.root, "git checkout -- .scico/arena.lock"))

    def test_reading_lock_allowed(self):
        self.assertIsNone(bash(self.root, "cat .scico/arena.lock"))
        self.assertIsNone(bash(self.root, "jq . .scico/arena.lock"))
        self.assertIsNone(bash(self.root, "git diff .scico/arena.lock"))

    def test_lock_with_any_shell_metacharacter_blocked(self):
        for cmd in [
            "cat .scico/arena.lock & python3 -c 'open(\".scico/arena.lock\",\"w\")'",
            "diff <(echo x) .scico/arena.lock",
            "cat .scico/arena.lock >(tee .scico/arena.lock)",
            "{ cat .scico/arena.lock; }",
            "cat $LOCK .scico/arena.lock",
            "cat .scico/arena.lock | jq .",
        ]:
            self.assertIsNotNone(bash(self.root, cmd), cmd)

    def test_git_with_options_on_lock_blocked(self):
        self.assertIsNotNone(bash(self.root, "git diff --output=.scico/arena.lock HEAD"))
        self.assertIsNotNone(bash(self.root, "git show -o .scico/arena.lock"))

    def test_seal_with_glob_name_blocked(self):
        self.assertIsNotNone(bash(self.root, "python3 scripts/scico_ar*.py seal"))

    def test_deny_message_teaches(self):
        msg = edit(self.root, "tests/rules/coupon.test.ts")
        self.assertIn("test-change request", msg)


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
        report = arena.coverage(project(test=without(ALL_TAGGED, "BR-02")))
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

    def test_named_tests_cover_their_rules(self):
        report = arena.coverage(project())
        self.assertEqual((report["missing"], report["unnamed"]), ([], []))

    def test_a_tag_that_names_no_bug_is_unnamed_and_does_not_cover(self):
        test = without(ALL_TAGGED, "BR-04") + "// rule: BR-04 [happy]\n// rule: BR-04 catches: it works\n"
        report = arena.coverage(project(test=test))
        self.assertEqual(len(report["unnamed"]), 2)
        self.assertIn("BR-04", report["missing"])

    def test_a_verify_check_with_a_reason_covers_a_rule_and_is_listed(self):
        test = without(ALL_TAGGED, "BR-05") + "// rule: BR-05 verify: lint rule no-lowercase-codes, no runtime path\n"
        report = arena.coverage(project(test=test))
        self.assertNotIn("BR-05", report["missing"])
        self.assertEqual(report["verified"], {"BR-05": ["lint rule no-lowercase-codes, no runtime path"]})

    def test_there_is_no_cap_and_no_minimum_on_tests_per_rule(self):
        many = ALL_TAGGED + "".join(f"// rule: BR-02 catches: a different expiry bug number {n}\n" for n in range(6))
        self.assertEqual(arena.coverage(project(test=many))["unnamed"], [])
        self.assertEqual(arena.coverage(project())["missing"], [])

    def test_a_regression_test_names_its_finding_and_its_bug(self):
        text = "// rule: BR-04 bug: F-12 catches: refund above the captured amount accepted\n"
        self.assertEqual(arena.tags(text), [{"rule": "BR-04", "line": 1, "catches": "refund above the captured amount accepted",
                                             "verify": "", "bug": "F-12"}])

    def test_two_tags_on_one_line_read_separately(self):
        t = arena.tags("// rule: BR-01 catches: double apply bug here // nfr: NF-01 catches: slow lookup at p95")
        self.assertEqual([(x["rule"], x["catches"]) for x in t],
                         [("BR-01", "double apply bug here"), ("NF-01", "slow lookup at p95")])


FINDINGS_HEADER = "| id | source | severity | location | claim | status | decided |\n|---|---|---|---|---|---|---|\n"


class Affected(unittest.TestCase):
    """`test <IDs>` runs only the files tagged with those rules; the phase marker follows the result."""

    def setUp(self):
        self.root = project(test_command="echo ran")
        write(self.root, "tests/rules/other.test.ts", "// rule: BR-04 catches: a discount above the subtotal\nFAILME\n")
        write(self.root, "tests/rules/coupon.test.ts", "// rule: BR-01 catches: a coupon applied twice\n")

    def test_only_tagged_files_run(self):
        code, text = arena.run_affected(self.root, ["BR-01"])
        self.assertEqual(code, 0)
        self.assertIn("1 file(s)", text)
        self.assertIn("coupon.test.ts", text)
        self.assertNotIn("other.test.ts", text)

    def test_a_failing_affected_run_marks_the_phase_red(self):
        write(self.root, ".scico/arena.json", json.dumps({
            "protected": ["tests/rules/**"],
            "test_command": "true", "affected_command": "! grep -q FAILME {files}"}))
        code, _ = arena.run_affected(self.root, ["BR-04"])
        self.assertNotEqual(code, 0)
        self.assertEqual(arena.read_phase(self.root), "RED")

    def test_a_per_file_template_runs_once_per_file_with_its_stem(self):
        write(self.root, "tests/rules/third.test.ts", "// rule: BR-01 catches: a coupon applied twice\n")
        write(self.root, ".scico/arena.json", json.dumps({
            "protected": ["tests/rules/**"],
            "test_command": "true", "affected_command": "echo ran-{stem}"}))
        code, text = arena.run_affected(self.root, ["BR-01"])
        self.assertEqual(code, 0)
        self.assertIn("ran-coupon.test", text)
        self.assertIn("ran-third.test", text)

    def test_a_per_file_run_fails_when_any_file_fails(self):
        write(self.root, "tests/rules/third.test.ts", "// rule: BR-04 catches: a discount above the subtotal\n")
        write(self.root, ".scico/arena.json", json.dumps({
            "protected": ["tests/rules/**"],
            "test_command": "true", "affected_command": "! grep -q FAILME {file}"}))
        code, _ = arena.run_affected(self.root, ["BR-04"])
        self.assertNotEqual(code, 0)

    def test_a_passing_affected_run_marks_the_phase_green(self):
        write(self.root, ".scico/arena.json", json.dumps({
            "protected": ["tests/rules/**"], "test_command": "true"}))
        code, _ = arena.run_affected(self.root, ["BR-01"])
        self.assertEqual((code, arena.read_phase(self.root)), (0, "GREEN"))

    def test_an_untested_rule_is_reported_not_run(self):
        code, text = arena.run_affected(self.root, ["BR-02"])
        self.assertEqual(code, 1)
        self.assertIn("no test file is tagged", text)

    def test_bad_ids_are_refused(self):
        self.assertEqual(arena.run_affected(self.root, ["nonsense"])[0], 64)

    def test_arbiter_writes_flip_the_phase_to_red(self):
        write(self.root, ".scico/phase", "GREEN\n")
        arena.write_phase(self.root, "RED")
        self.assertEqual(arena.read_phase(self.root), "RED")

    def test_gate_green_marks_the_phase_green_and_red_marks_it_red(self):
        arena.seal(self.root)
        write(self.root, ".scico/arena.json", json.dumps({
            "protected": ["tests/rules/**"], "test_command": "false"}))
        arena.gate(self.root)
        self.assertEqual(arena.read_phase(self.root), "RED")


class ReviewDiff(unittest.TestCase):
    def git(self, *args):
        import subprocess
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        write(self.root, "a.txt", "one\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.git("checkout", "-qb", "feature")

    def test_a_large_diff_warns_and_lists_files_by_size(self):
        write(self.root, "big.txt", "x\n" * (arena.LARGE_DIFF + 5))
        write(self.root, "small.txt", "y\n")
        code, text = arena.review_diff(self.root, "main")
        self.assertEqual(code, 0)
        self.assertIn("LARGE", text)
        first = read(self.root, ".scico/review.files").splitlines()[0]
        self.assertTrue(first.endswith("big.txt"))

    def test_a_small_diff_does_not_warn(self):
        write(self.root, "small.txt", "y\n")
        self.assertNotIn("LARGE", arena.review_diff(self.root, "main")[1])

    def test_diff_holds_committed_edited_and_new_files_but_not_scico_state(self):
        write(self.root, "a.txt", "one\ntwo\n")
        write(self.root, "new.txt", "fresh\n")
        write(self.root, ".scico/state.md", "state\n")
        code, text = arena.review_diff(self.root, "main")
        self.assertEqual(code, 0)
        body = read(self.root, ".scico/review.diff")
        self.assertIn("+two", body)
        self.assertIn("+fresh", body)
        self.assertNotIn("state.md", body)
        self.assertIn("2 file(s)", text)

    def test_empty_diff_is_reported(self):
        code, text = arena.review_diff(self.root, "main")
        self.assertEqual(code, 1)
        self.assertIn("nothing changed", text)

    def test_unknown_base_is_reported(self):
        self.assertEqual(arena.review_diff(self.root, "nope")[0], 1)


class Gate(unittest.TestCase):
    def sealed(self, **kw):
        root = project(**kw)
        arena.seal(root)
        return root

    def test_green_project_passes(self):
        self.assertEqual(arena.gate(self.sealed(test_command="true")), [])

    def test_a_test_that_names_no_bug_fails_gate(self):
        root = self.sealed(test=ALL_TAGGED + "// rule: BR-02 [happy]\n", test_command="true")
        self.assertTrue(any("BR-02" in f and "which bug" in f for f in arena.gate(root, run_tests=False)))

    def test_a_suite_command_that_defeats_the_cache_fails_gate(self):
        for command in ("pnpm exec turbo run test --force", "jest --no-cache", "FOO=1 vitest --runInBand"):
            self.assertTrue(any("cache" in f for f in arena.gate(self.sealed(test_command=command), run_tests=False)),
                            command)
        self.assertEqual(arena.gate(self.sealed(test_command="turbo run test --affected"), run_tests=False), [])

    def test_failing_suite_fails_gate(self):
        self.assertTrue(arena.gate(self.sealed(test_command="false")))

    def test_missing_rule_fails_gate(self):
        root = self.sealed(test=without(ALL_TAGGED, "BR-02"))
        self.assertTrue(any("BR-02" in f for f in arena.gate(root, run_tests=False)))

    def test_open_bug_finding_fails_gate(self):
        f = FINDINGS_HEADER + "| F-1 | scico-reviewer | bug | src/coupon.ts:1 | x | open | — |\n"
        self.assertTrue(arena.gate(self.sealed(findings=f), run_tests=False))

    def test_open_blocker_quality_finding_fails_gate(self):
        f = FINDINGS_HEADER + "| F-2 | scico-quality-reviewer | blocker | src/a.ts:1 | x | open | — |\n"
        self.assertTrue(arena.gate(self.sealed(findings=f), run_tests=False))

    def test_fixed_or_minor_findings_pass(self):
        f = FINDINGS_HEADER + (
            "| F-1 | scico-reviewer | critical | a:1 | x | fixed | captain |\n"
            "| F-2 | scico-reviewer | nit | a:2 | y | open | — |\n"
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



def post(root, store, agent_type=None, tool="Bash"):
    event = {"tool_name": tool, "tool_input": {"command": "x"}, "cwd": root, "session_id": "s1"}
    if agent_type:
        event["agent_type"] = agent_type
        event["agent_id"] = "a1"
    return arena.post_tool(event, root, store)


def read(root, rel_path):
    with open(os.path.join(root, rel_path)) as f:
        return f.read()


class Watchdog(unittest.TestCase):
    """Content-based enforcement: whatever command ran, Arbiter's files end up as Arbiter left them."""

    def setUp(self):
        self.root = project()
        self.store = tempfile.mkdtemp()
        self.assertIsNone(post(self.root, self.store, "scico:arbiter", "Write"))  # Arbiter's first write seeds the store

    def test_arbiter_change_is_sealed_automatically(self):
        write(self.root, "tests/rules/coupon.test.ts", ALL_TAGGED + "// rule: BR-02 more\n")
        event = {"tool_name": "Edit", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"file_path": os.path.join(self.root, "tests/rules/coupon.test.ts")}}
        self.assertIsNone(arena.post_tool(event, self.root, self.store))
        self.assertEqual(arena.verify(self.root), [])

    def test_captain_tamper_by_any_means_is_reverted(self):
        write(self.root, "tests/rules/coupon.test.ts", "// weakened\n")
        reason = post(self.root, self.store)
        self.assertIn("tests/rules/coupon.test.ts", reason)
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)
        self.assertEqual(arena.revert_count(self.root, self.store), 1)

    def test_captain_added_test_file_is_removed(self):
        write(self.root, "tests/rules/fake.test.ts", "// rule: BR-02\n")
        self.assertIsNotNone(post(self.root, self.store, "scico:scico-agent"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))

    def test_captain_deleted_test_file_is_restored(self):
        os.remove(os.path.join(self.root, "tests/rules/coupon.test.ts"))
        self.assertIsNotNone(post(self.root, self.store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_captain_rewriting_lock_and_test_together_is_reverted(self):
        write(self.root, "tests/rules/coupon.test.ts", "// weakened\n")
        arena.seal(self.root)  # a consistent forgery of the in-project lock
        self.assertIsNotNone(post(self.root, self.store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)
        self.assertEqual(arena.verify(self.root), [])

    def test_captain_editing_arena_config_is_reverted(self):
        before = read(self.root, ".scico/arena.json")
        write(self.root, ".scico/arena.json", json.dumps({"protected": []}))
        self.assertIsNotNone(post(self.root, self.store))
        self.assertEqual(read(self.root, ".scico/arena.json"), before)

    def test_untouched_files_pass_quietly(self):
        write(self.root, "src/coupon.ts", "export const x = 2\n")
        self.assertIsNone(post(self.root, self.store))

    def test_no_arena_no_watchdog(self):
        root = tempfile.mkdtemp()
        self.assertIsNone(arena.post_tool({"tool_name": "Bash", "cwd": root}, root, self.store))
        self.assertFalse(os.path.exists(arena.project_store(root, self.store, create=False)))

    def test_first_run_trusts_a_matching_lock(self):
        arena.seal(self.root)
        fresh_store = tempfile.mkdtemp()
        self.assertIsNone(post(self.root, fresh_store))
        write(self.root, "tests/rules/coupon.test.ts", "// weakened\n")
        self.assertIsNotNone(post(self.root, fresh_store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_first_run_with_tampered_lockless_state_is_reported(self):
        fresh_store = tempfile.mkdtemp()
        os.remove(os.path.join(self.root, ".scico/arena.lock")) if os.path.exists(os.path.join(self.root, ".scico/arena.lock")) else None
        arena.seal(self.root)
        write(self.root, "tests/rules/coupon.test.ts", "// weakened before the watchdog ever ran\n")
        self.assertIn("could not be confirmed", post(self.root, fresh_store) or "")

    def test_unconfirmed_state_is_never_adopted(self):
        fresh_store = tempfile.mkdtemp()
        arena.seal(self.root)
        write(self.root, "tests/rules/coupon.test.ts", "// weakened before the watchdog ever ran\n")
        self.assertIn("could not be confirmed", post(self.root, fresh_store) or "")
        self.assertIn("could not be confirmed", post(self.root, fresh_store) or "")  # still reported, not trusted

    def test_manifest_entry_outside_project_is_ignored(self):
        sdir = arena.project_store(self.root, self.store)
        outside = tempfile.mkdtemp()
        with open(os.path.join(sdir, "manifest.json")) as f:
            manifest = json.load(f)
        manifest["../" + os.path.basename(outside) + "/pwned"] = "0" * 64
        with open(os.path.join(sdir, "manifest.json"), "w") as f:
            json.dump(manifest, f)
        post(self.root, self.store)
        self.assertFalse(os.path.exists(os.path.join(outside, "pwned")))

    def test_store_is_private(self):
        store = os.path.join(tempfile.mkdtemp(), "s")
        sdir = arena.project_store(self.root, store)
        self.assertEqual(os.stat(store).st_mode & 0o077, 0)
        self.assertTrue(os.path.isdir(sdir))

    def test_shared_store_is_refused(self):
        store = tempfile.mkdtemp()
        os.chmod(store, 0o777)
        with self.assertRaises(PermissionError):
            arena.project_store(self.root, store)

    def test_captain_cannot_touch_the_store(self):
        self.assertIsNotNone(bash(self.root, "rm -rf ~/.cache/scico-arena"))
        self.assertIsNotNone(bash(self.root, f"echo 1 > {arena.default_store()}/x/arbiter-busy"))
        store_file = os.path.join(arena.default_store(), "x", "manifest.json")
        event = {"tool_name": "Write", "cwd": self.root, "tool_input": {"file_path": store_file}}
        self.assertIsNotNone(arena.guard(event, self.root))

    def test_corrupt_manifest_is_tampering(self):
        sdir = arena.project_store(self.root, self.store)
        write(sdir, "manifest.json", "not json")
        for _ in range(2):
            self.assertIn("could not be confirmed", post(self.root, self.store) or "")
        self.assertEqual(read(sdir, "manifest.json"), "not json")

    def test_missing_manifest_after_seeding_is_never_reseeded_by_captain(self):
        arena.seal(self.root)  # lock matches the project
        os.remove(os.path.join(arena.project_store(self.root, self.store), "manifest.json"))
        self.assertIn("could not be confirmed", post(self.root, self.store) or "")

    def test_arbiter_edit_does_not_launder_captain_tamper(self):
        arena.pre_tool({"tool_name": "Edit", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                        "tool_input": {"file_path": os.path.join(self.root, "tests/rules/coupon.test.ts")}},
                       self.root, self.store)
        write(self.root, "tests/rules/fake.test.ts", "// rule: BR-02 slipped in by Captain\n")
        write(self.root, "tests/rules/coupon.test.ts", ALL_TAGGED + "// arbiter edit\n")
        event = {"tool_name": "Edit", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"file_path": os.path.join(self.root, "tests/rules/coupon.test.ts")}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))
        self.assertIn("arbiter edit", read(self.root, "tests/rules/coupon.test.ts"))
        self.assertIsNone(post(self.root, self.store))

    def test_arbiter_read_does_not_launder_captain_tamper(self):
        write(self.root, "tests/rules/coupon.test.ts", "// weakened by Captain\n")
        event = {"tool_name": "Read", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"file_path": os.path.join(self.root, "tests/rules/coupon.test.ts")}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_arbiter_bash_alone_is_accepted_whole(self):
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        write(self.root, "tests/rules/__snapshots__/a.snap", "generated by the runner\n")
        event = {"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"command": "npx vitest run -u"}}
        self.assertIsNone(arena.post_tool(event, self.root, self.store))
        self.assertTrue(os.path.exists(os.path.join(self.root, "tests/rules/__snapshots__/a.snap")))

    def test_arbiter_bash_keeps_only_its_own_targets(self):
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        write(self.root, "tests/rules/fake.test.ts", "// slipped in by Captain\n")
        post(self.root, self.store)  # a Captain-side call ran inside Arbiter's window
        write(self.root, "tests/rules/new.test.ts", "// rule: BR-02 written by Arbiter\n")
        event = {"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"command": "cat > tests/rules/new.test.ts <<'T'\n// rule: BR-02\nT"}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))
        self.assertTrue(os.path.exists(os.path.join(self.root, "tests/rules/new.test.ts")))

    def test_captain_call_still_running_counts_as_activity(self):
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        arena.pre_tool({"tool_name": "Bash", "cwd": self.root}, self.root, self.store)  # Captain starts, not finished
        write(self.root, "tests/rules/fake.test.ts", "// slipped in by Captain\n")
        event = {"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"command": "npx vitest run"}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))

    def test_captain_call_spanning_arbiter_start_counts(self):
        arena.pre_tool({"tool_name": "Bash", "cwd": self.root}, self.root, self.store)  # Captain starts first
        time.sleep(0.01)
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        write(self.root, "tests/rules/fake.test.ts", "// slipped in by Captain's long call\n")
        event = {"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"command": "npx vitest run"}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))

    def test_parallel_captain_call_still_in_flight_counts(self):
        captain = lambda i: {"tool_name": "Bash", "cwd": self.root, "tool_use_id": i}
        arena.pre_tool(captain("A"), self.root, self.store)  # long call, never finishes here
        arena.pre_tool(captain("B"), self.root, self.store)
        arena.post_tool(captain("B"), self.root, self.store)  # B ends: last start < last end
        time.sleep(0.01)
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        write(self.root, "tests/rules/fake.test.ts", "// written by Captain's call A\n")
        event = {"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root,
                 "tool_input": {"command": "npx vitest run"}}
        self.assertIsNotNone(arena.post_tool(event, self.root, self.store))
        self.assertFalse(os.path.exists(os.path.join(self.root, "tests/rules/fake.test.ts")))

    def test_human_seal_from_terminal_is_kept(self):
        write(self.root, "tests/rules/coupon.test.ts", ALL_TAGGED + "// loosened by the human\n")
        arena.human_seal(self.root, self.store, interactive=True, environ={})  # the user's own terminal
        self.assertIsNone(post(self.root, self.store))
        self.assertIn("loosened by the human", read(self.root, "tests/rules/coupon.test.ts"))
        self.assertEqual(arena.verify(self.root), [])

    def test_seal_refused_without_a_human_terminal(self):
        write(self.root, "tests/rules/coupon.test.ts", "// weakened\n")
        with self.assertRaises(PermissionError):
            arena.human_seal(self.root, self.store, interactive=False, environ={})
        with self.assertRaises(PermissionError):
            arena.human_seal(self.root, self.store, interactive=True, environ={"CLAUDECODE": "1"})
        self.assertIsNotNone(post(self.root, self.store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_human_seal_is_flagged_at_the_gate(self):
        arena.human_seal(self.root, self.store, interactive=True, environ={})
        self.assertEqual(arena.human_seal_count(self.root, self.store), 1)

    def test_old_inflight_record_still_counts(self):
        arena.pre_tool({"tool_name": "Bash", "cwd": self.root, "tool_use_id": "old"}, self.root, self.store)
        sdir = arena.project_store(self.root, self.store)
        record = os.path.join(sdir, "captain-inflight", "old")
        os.utime(record, (0, 0))
        for name in ("captain-start", "captain-end"):
            write(sdir, name, "0")
        arena.pre_tool({"tool_name": "Bash", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        self.assertTrue(arena.captain_overlapped(sdir))

    def test_symlinked_test_is_restored_not_crashed(self):
        path = os.path.join(self.root, "tests/rules/coupon.test.ts")
        os.remove(path)
        os.symlink("/nonexistent/target", path)
        self.assertIsNotNone(post(self.root, self.store))
        self.assertFalse(os.path.islink(path))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_watchdog_crash_is_reported_to_the_agent(self):
        import io, contextlib
        old = arena.post_tool
        arena.post_tool = lambda *a: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            sys_stdin = io.StringIO(json.dumps({"tool_name": "Bash", "cwd": self.root}))
            with contextlib.redirect_stderr(io.StringIO()):
                import sys
                real, sys.stdin = sys.stdin, sys_stdin
                try:
                    self.assertEqual(arena.main(["x", "watch"]), 2)
                finally:
                    sys.stdin = real
        finally:
            arena.post_tool = old

    def test_first_ever_tool_call_cannot_tamper(self):
        arena.seal(self.root)
        fresh_store = tempfile.mkdtemp()
        arena.pre_tool({"tool_name": "Bash", "cwd": self.root}, self.root, fresh_store)  # before the tool runs
        write(self.root, "tests/rules/coupon.test.ts", "// gone\n")
        self.assertIsNotNone(post(self.root, fresh_store))
        self.assertEqual(read(self.root, "tests/rules/coupon.test.ts"), ALL_TAGGED)

    def test_arbiter_busy_defers_revert(self):
        arena.pre_tool({"tool_name": "Edit", "agent_type": "scico:arbiter", "agent_id": "a1", "cwd": self.root}, self.root, self.store)
        write(self.root, "tests/rules/coupon.test.ts", ALL_TAGGED + "// arbiter mid-edit\n")
        self.assertIsNone(post(self.root, self.store))
        self.assertIn("mid-edit", read(self.root, "tests/rules/coupon.test.ts"))

if __name__ == "__main__":
    unittest.main()
