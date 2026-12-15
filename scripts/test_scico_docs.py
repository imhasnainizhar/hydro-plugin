import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scico_docs as docs  # noqa: E402

MEMBERS = """# Members
BR-01  Actor: admin. An admin can invite a member.
BR-02  Actor: member. A member cannot invite anyone.
~~BR-03~~ replaced by BR-04
BR-04  ASSUMED 2026-12-14: an invite expires after 7 days.
"""
BILLING = """# Billing
BR-10  Actor: owner. Only the owner can change the plan.
NF-01  Opening the plan page responds in 300 ms at p95.
"""
TEST = """// rule: BR-01 catches: an invite that never expires
// rule: BR-01 catches: an invite accepted twice
// rule: BR-02 catches: a member kept after removal
// rule: BR-10 catches: a non-owner changing the plan
// nfr: NF-01 verify: load test in CI, no unit path
"""
DECISION = """# D-01 Roles are per workspace
Status: active
Rules: BR-01, BR-02

Workspace-level roles keep the matrix small.
"""
IMPL = "# Roles\n\nThe invite check serves BR-01 and BR-02.\n"


def project(members=MEMBERS, billing=BILLING, decision=DECISION, impl=IMPL, with_arena=True, cfg=None):
    root = tempfile.mkdtemp()

    def put(path, text):
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    put("scico/business/members.md", members)
    put("scico/business/billing.md", billing)
    if decision is not None:
        put("scico/decisions/D-01-roles-per-workspace.md", decision)
    if impl is not None:
        put("scico/implementation/roles.md", impl)
    if with_arena:
        put("tests/rules/a.test.ts", TEST)
        put(".scico/arena.json", json.dumps({"protected": ["tests/rules/**"], "test_command": "true"}))
    if cfg is not None:
        put(".scico/docs.json", json.dumps(cfg))
    return root


def slurp(root, path):
    with open(os.path.join(root, path)) as f:
        return f.read()


def synced(root):
    docs.write(root)
    return root


class GeneratedFiles(unittest.TestCase):
    def test_business_index_lists_every_rule_with_its_file_and_status(self):
        root = synced(project())
        text = slurp(root, "scico/business/index.md")
        self.assertIn("| BR-01 | ACTIVE | [members.md](members.md) |", text)
        self.assertIn("| BR-03 | DEPRECATED |", text)
        self.assertIn("| BR-04 | ASSUMED |", text)
        self.assertIn("| BR-10 | ACTIVE | [billing.md](billing.md) |", text)
        self.assertIn("| NF-01 |", text)

    def test_ids_are_ordered_by_number_not_by_text(self):
        extra = MEMBERS + "BR-9  Actor: x. Nine.\nBR-100  Actor: x. Hundred.\n"
        text = docs.render_business_index(project(members=extra))
        self.assertLess(text.index("| BR-9 |"), text.index("| BR-10 |"))
        self.assertLess(text.index("| BR-10 |"), text.index("| BR-100 |"))

    def test_decisions_index_shows_status_and_rules(self):
        root = synced(project())
        text = slurp(root, "scico/decisions/index.md")
        self.assertIn("| D-01 | [Roles are per workspace](D-01-roles-per-workspace.md) | active | BR-01, BR-02 |", text)

    def test_trace_maps_rules_to_tests_and_flags_gaps(self):
        root = synced(project())
        text = slurp(root, "scico/trace.md")
        self.assertIn("| BR-01 | ACTIVE | members.md | `tests/rules/a.test.ts` | 2 |  |", text)
        self.assertIn("| BR-04 | ASSUMED | members.md | - | - | no test |", text)
        self.assertIn("Rules without a test: 1", text)

    def test_retired_and_deferred_rules_are_not_gaps(self):
        members = MEMBERS + "BR-05  DEFERRED by user 2026-12-14: bulk invites.\n"
        text = docs.render_trace(project(members=members))
        self.assertIn("| BR-03 | DEPRECATED | members.md | - | - |  |", text)
        self.assertIn("| BR-05 | DEFERRED | members.md | - | - |  |", text)

    def test_a_ci_check_never_closes_a_gap(self):
        root = project(cfg={"checks": {"BR-04": "review only: x"}})
        self.assertIn("| BR-04 | ASSUMED | members.md | - | - | no test |", docs.render_trace(root))

    def test_trace_without_arena_says_so_and_still_lists_rules(self):
        text = docs.render_trace(project(with_arena=False))
        self.assertIn("No `.scico/arena.json` yet", text)
        self.assertIn("| BR-01 |", text)

    def test_generating_twice_changes_nothing(self):
        root = synced(project())
        first = {p: slurp(root, p) for p in docs.generated_targets(root)}
        docs.write(root)
        second = {p: slurp(root, p) for p in docs.generated_targets(root)}
        self.assertEqual(first, second)


class Checks(unittest.TestCase):
    def test_a_clean_project_has_no_problems(self):
        self.assertEqual(docs.check(synced(project())), [])

    def test_stale_or_missing_generated_files_are_reported(self):
        root = project()
        self.assertTrue(any("missing" in p for p in docs.check(root)))
        docs.write(root)
        with open(os.path.join(root, "scico/business/members.md"), "a") as f:
            f.write("BR-20  Actor: admin. An admin can remove a member.\n")
        self.assertTrue(any("scico/business/index.md is stale" in p for p in docs.check(root)))

    def test_technical_words_in_a_rule_are_reported_with_the_line(self):
        root = synced(project(members=MEMBERS + "BR-20  Actor: system. The endpoint returns a JSON error.\n"))
        problems = docs.check(root)
        self.assertTrue(any("members.md:6" in p and "'endpoint', 'json'" in p for p in problems), problems)

    def test_words_that_only_contain_a_technical_word_are_fine(self):
        root = synced(project(members=MEMBERS + "BR-20  Actor: guest. A guest sees the apiary page.\n"))
        self.assertEqual(docs.check(root), [])

    def test_a_project_can_allow_a_domain_word(self):
        members = MEMBERS + "BR-20  Actor: guest. A guest can book a database consultation.\n"
        self.assertTrue(docs.check(synced(project(members=members))))
        self.assertEqual(docs.check(synced(project(members=members, cfg={"allow": ["database"]}))), [])

    def test_a_project_can_ban_more_words(self):
        members = MEMBERS + "BR-20  Actor: system. The graphql layer stays hidden.\n"
        self.assertEqual(docs.check(synced(project(members=members))), [])
        self.assertTrue(docs.check(synced(project(members=members, cfg={"ban": ["graphql"]}))))

    def test_a_business_file_may_not_point_at_design(self):
        for line in ("BR-20  Actor: admin. See D-03 for why.\n", "BR-20  Actor: admin. Built as in scico/implementation/roles.md.\n"):
            root = synced(project(members=MEMBERS + line))
            self.assertTrue(any("references go one way" in p for p in docs.check(root)), line)

    def test_an_id_defined_twice_is_reported(self):
        root = synced(project(billing=BILLING + "BR-01  Actor: owner. Duplicate.\n"))
        self.assertTrue(any("BR-01 is already defined in scico/business/" in p for p in docs.check(root)))

    def test_an_area_file_that_is_too_long_is_reported(self):
        long_file = MEMBERS + "".join(f"BR-{200 + n}  Actor: admin. Rule {n}.\n" for n in range(310))
        self.assertTrue(any("split it by area" in p for p in docs.check(synced(project(members=long_file)))))

    def test_an_implementation_file_must_cite_a_rule_that_exists(self):
        self.assertTrue(any("cites no rule ID" in p for p in docs.check(synced(project(impl="# Roles\nNo ids here.\n")))))
        self.assertTrue(any("BR-99, which no business file defines" in p
                            for p in docs.check(synced(project(impl="# Roles\nServes BR-99.\n")))))

    def test_a_decision_needs_status_rules_and_a_matching_name(self):
        problems = docs.check(synced(project(decision="# D-01 Roles\n\nNo status.\n")))
        self.assertTrue(any("needs a line 'Status:" in p for p in problems), problems)
        self.assertTrue(any("needs a line 'Rules:" in p for p in problems), problems)
        problems = docs.check(synced(project(decision=DECISION.replace("# D-01", "# D-07"))))
        self.assertTrue(any("must start with D-01" in p for p in problems), problems)

    def test_a_decision_with_no_rules_says_none(self):
        decision = DECISION.replace("Rules: BR-01, BR-02", "Rules: none")
        self.assertEqual(docs.check(synced(project(decision=decision))), [])

    def test_a_decision_cannot_be_superseded_by_a_missing_decision(self):
        decision = DECISION.replace("Status: active", "Status: superseded by D-09")
        self.assertTrue(any("D-09, which does not exist" in p for p in docs.check(synced(project(decision=decision)))))

    def test_an_active_decision_may_not_cite_a_retired_rule(self):
        decision = DECISION.replace("BR-01, BR-02", "BR-03")
        self.assertTrue(any("retired" in p for p in docs.check(synced(project(decision=decision)))))
        retired = decision.replace("Status: active", "Status: superseded by D-01")
        self.assertFalse(any("retired" in p for p in docs.check(synced(project(decision=retired)))))


class ArenaReadsTheFolder(unittest.TestCase):
    def test_arena_coverage_reads_every_area_file(self):
        import scico_arena as arena
        root = project()
        result = arena.coverage(root)
        self.assertEqual(sorted(result["rules"]), ["BR-01", "BR-02", "BR-03", "BR-04", "BR-10", "NF-01"])
        self.assertEqual(result["missing"], ["BR-04"])

    def test_the_generated_index_is_not_read_as_rules(self):
        import scico_arena as arena
        root = synced(project())
        self.assertEqual(sorted(arena.coverage(root)["rules"]), ["BR-01", "BR-02", "BR-03", "BR-04", "BR-10", "NF-01"])


ACCESS = """# Access
| Role | Invite | Remove | Change plan |
|---|---|---|---|
| Owner | BR-01 | BR-01 | BR-10 |
| Admin | BR-01 | BR-01 | BR-10 |
| Member | BR-02 | BR-02 | BR-10 |
"""


def with_access(text):
    root = project()
    with open(os.path.join(root, "scico/business/access.md"), "w") as f:
        f.write(text)
    return synced(root)


class PermissionMatrix(unittest.TestCase):
    def test_a_full_matrix_is_fine(self):
        self.assertEqual(docs.check(with_access(ACCESS)), [])

    def test_a_cell_without_a_rule_is_reported_with_its_role_and_column(self):
        problems = docs.check(with_access(ACCESS.replace("| Member | BR-02 | BR-02 | BR-10 |", "| Member | BR-02 |  | BR-10 |")))
        self.assertTrue(any("'Member' has no rule in column 3" in p for p in problems), problems)

    def test_a_cell_that_names_an_unknown_rule_is_reported(self):
        problems = docs.check(with_access(ACCESS.replace("| Owner | BR-01 | BR-01 | BR-10 |", "| Owner | BR-77 | BR-01 | BR-10 |")))
        self.assertTrue(any("BR-77, which no business file defines" in p for p in problems), problems)


class GateAndRegisteredChecks(unittest.TestCase):
    def test_the_gate_reports_docs_problems_and_clears_when_they_are_fixed(self):
        import scico_arena as arena
        root = project()
        arena.seal(root)
        failures = arena.gate(root, run_tests=False)
        self.assertTrue(any(f.startswith("docs: scico/business/index.md is missing") for f in failures), failures)
        docs.write(root)
        self.assertEqual([f for f in arena.gate(root, run_tests=False) if f.startswith("docs:")], [])

    def test_the_gate_ignores_docs_for_a_project_without_the_business_folder(self):
        import scico_arena as arena
        root = tempfile.mkdtemp()
        self.assertEqual(arena.docs_problems(root), [])

    def test_only_a_tagged_test_covers_a_rule(self):
        import scico_arena as arena
        root = project(cfg={"checks": {"BR-04": "review only: tone of the expiry mail needs a human"}})
        self.assertEqual(arena.coverage(root)["missing"], ["BR-04"])


class Hook(unittest.TestCase):
    def test_a_write_under_scico_regenerates_and_reports_problems(self):
        root = project(members=MEMBERS + "BR-06  Actor: admin. The API returns 403 for members.\n")
        text = docs.hook({"tool_input": {"file_path": os.path.join(root, "scico/business/members.md")}}, root)
        self.assertIn("problem", text)
        self.assertTrue(os.path.exists(os.path.join(root, "scico/trace.md")))

    def test_a_clean_write_says_nothing(self):
        root = project()
        self.assertIsNone(docs.hook({"tool_input": {"file_path": os.path.join(root, "scico/glossary.md")}}, root))

    def test_writes_outside_scico_are_ignored(self):
        root = project()
        self.assertIsNone(docs.hook({"tool_input": {"file_path": os.path.join(root, "src/a.ts")}}, root))
        self.assertFalse(os.path.exists(os.path.join(root, "scico/trace.md")))


if __name__ == "__main__":
    unittest.main()
