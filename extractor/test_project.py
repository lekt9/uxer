"""Falsifiable unit test for the pure projection logic.

This is transformation unit-testing on realistically-shaped synthetic rows.
It is NOT the bench and makes NO claim of real measurement. The bench
(bench/run_bench.sh) is the only thing that turns a lane green. This test only
proves the read-only projection regroups, classifies, cites, and pins the SQL
contract correctly.

Run from harness root:
    python3 -m unittest extractor.test_project -v
or directly:
    python3 extractor/test_project.py
"""

import unittest

from extractor.read_issues import query_sql, DECLARED_ISSUE_TYPES
from extractor.project import cluster, classify_issue_type, to_evidence_card


def _row(created_at, issue_id, issue_type, context_string):
    return {
        "created_at": created_at,
        "issue_id": issue_id,
        "issue_type": issue_type,
        "context_string": context_string,
    }


class TestClassifyIssueType(unittest.TestCase):
    def test_declared_type_passes_through_unchanged(self):
        # A declared type is surfaced verbatim, never rewritten.
        self.assertEqual(classify_issue_type("click_rage"), "click_rage")
        self.assertEqual(classify_issue_type("dead_click"), "dead_click")

    def test_undeclared_type_becomes_literal_unknown(self):
        # 'memory' exists in OpenReplay's full enum but is NOT a declared
        # harness lane. It must surface as 'unknown', not be reclassified to
        # any declared type and not be mapped by a heuristic.
        result = classify_issue_type("memory")
        self.assertEqual(result, "unknown")
        self.assertNotIn(result, DECLARED_ISSUE_TYPES)


class TestCluster(unittest.TestCase):
    def test_three_rows_same_key_collapse_to_one_cluster_count_three(self):
        rows = [
            _row(100, "i1", "click_rage", "#submit-btn"),
            _row(150, "i2", "click_rage", "#submit-btn"),
            _row(220, "i3", "click_rage", "#submit-btn"),
        ]
        clusters = cluster(rows)
        self.assertEqual(len(clusters), 1)
        c = clusters[0]
        self.assertEqual(c["count"], 3)
        self.assertEqual(c["first_ts"], 100)
        self.assertEqual(c["last_ts"], 220)
        self.assertEqual(c["issue_ids"], ["i1", "i2", "i3"])

    def test_two_distinct_selectors_yield_two_clusters(self):
        rows = [
            _row(100, "i1", "click_rage", "#submit-btn"),
            _row(110, "i2", "click_rage", "#submit-btn"),
            _row(120, "i3", "dead_click", "#fake-link"),
        ]
        clusters = cluster(rows)
        self.assertEqual(len(clusters), 2)
        counts = sorted(c["count"] for c in clusters)
        self.assertEqual(counts, [1, 2])


class TestToEvidenceCard(unittest.TestCase):
    def test_card_cites_real_source_and_declared_enum(self):
        rows = [
            _row(100, "i1", "click_rage", "#submit-btn"),
            _row(150, "i2", "click_rage", "#submit-btn"),
        ]
        c = cluster(rows)[0]
        card = to_evidence_card(c, "lane-02-click-rage", "https://replay/abc")
        self.assertIn("issues_ch.py", card["citation"]["source"])
        self.assertEqual(
            card["citation"]["issue_type_enum"],
            DECLARED_ISSUE_TYPES["click_rage"],
        )
        self.assertEqual(card["selector"], "#submit-btn")
        self.assertEqual(card["occurrences"], 2)
        self.assertEqual(card["distinct_issue_ids"], 2)
        self.assertEqual(card["lane_id"], "lane-02-click-rage")
        self.assertEqual(card["replay_url"], "https://replay/abc")

    def test_unknown_type_card_does_not_fabricate_an_enum(self):
        rows = [_row(100, "i1", "memory", "#some-node")]
        c = cluster(rows)[0]
        card = to_evidence_card(c, "lane-unknown", "https://replay/xyz")
        self.assertEqual(card["issue_type"], "unknown")
        self.assertIsNone(card["citation"]["issue_type_enum"])


class TestQuerySqlContract(unittest.TestCase):
    def test_sql_carries_real_contract_markers(self):
        sql = query_sql("sess-123", "proj-9", "click_rage")
        self.assertIsInstance(sql, str)
        self.assertIn("experimental.issues", sql)
        self.assertIn("`$event_name` = 'ISSUE'", sql)
        self.assertIn("product_analytics.events", sql)

    def test_sql_uses_named_params_not_fstring_interpolation(self):
        # The session_id argument must NEVER appear as a literal in the SQL.
        # Presence of the named placeholders proves parameter binding, the
        # absence of the literal proves no f-string interpolation and no
        # fabricated literal / no injection surface.
        sql = query_sql("sess-123", "proj-9", "click_rage")
        self.assertNotIn("sess-123", sql)
        self.assertNotIn("proj-9", sql)
        self.assertIn("%(session_id)s", sql)
        self.assertIn("%(project_id)s", sql)
        self.assertIn("%(type)s", sql)


if __name__ == "__main__":
    unittest.main(verbosity=2)
