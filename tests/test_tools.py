import sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from diff_versions import diff_matrices, diff_rankings
from reciprocity import analyze_reciprocity
from scoring import load_ranking_csv, rank_passports

class TestPassportReportsTools(unittest.TestCase):
    def test_scoring_and_tie_breaking(self):
        ranked = rank_passports(load_ranking_csv(ROOT / "data" / "synthetic_rankings_v1.csv"))
        self.assertEqual((ranked[0].row.code, ranked[0].row.mobility_score, ranked[0].global_rank), ("SYN_A", 160, 1))
        self.assertEqual((ranked[1].global_rank, ranked[2].global_rank, ranked[3].global_rank), (2, 2, 3))

    def test_evisa_excluded(self):
        syn_g = next(r for r in load_ranking_csv(ROOT / "data" / "synthetic_rankings_v1.csv") if r.code == "SYN_G")
        self.assertEqual(syn_g.mobility_score, 80)

    def test_diffs_and_reciprocity(self):
        self.assertEqual(len(diff_matrices(ROOT / "data" / "synthetic_matrix_v1.csv", ROOT / "data" / "synthetic_matrix_v2.csv")), 2)
        self.assertTrue(len(diff_rankings(ROOT / "data" / "synthetic_rankings_v1.csv", ROOT / "data" / "synthetic_rankings_v2.csv")) >= 5)
        summary = analyze_reciprocity(ROOT / "data" / "synthetic_matrix_v1.csv")
        self.assertEqual((summary["unordered_pairs"], summary["narrow_reciprocal_visa_free"], summary["broad_reciprocal_accessible"]), (10, 1, 3))


class TestSnapshots(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.a, self.b = [Path(directory.name) / name for name in ("a.csv", "b.csv")]

    def matrix(self, rows, path=None, extra=""):
        path = path or self.a
        path.write_text(f"origin,destination,category{extra}\n{rows}\n", encoding="utf-8")
        return path

    def ranking(self, rows, path=None):
        path = path or self.a
        path.write_text("code,country,visa_free,eta,visa_on_arrival,e_visa,visa_required\n"
                        + rows + "\n", encoding="utf-8")
        return path

    def test_raw_keys_match_labels(self):
        labels = ["Visa-Free", "eTA", "Visa on Arrival", "e-Visa", "Visa Required",
                  "Conditional Access", "Entry Not Permitted"]
        keys = ["visa-free", "eta", "visa-on-arrival", "e-visa", "visa-required",
                "conditional-access", "entry-not-permitted"]
        for path, values in [(self.a, labels), (self.b, keys)]:
            self.matrix("\n".join(f"A,{i},{v}\n{i},A,{v}" for i, v in enumerate(values)), path)
        self.assertEqual(diff_matrices(self.a, self.b), [])
        self.assertEqual(analyze_reciprocity(self.a), analyze_reciprocity(self.b))
        self.assertEqual(analyze_reciprocity(self.b), {
            "unordered_pairs": 7, "narrow_reciprocal_visa_free": 1,
            "broad_reciprocal_accessible": 3, "asymmetric_accessible": 0, "mutual_restricted": 4})

    def test_missing_review_and_unpaired_excluded(self):
        for value in ("", "Missing", "Under Review", "unverified", "under_review", "N/A"):
            with self.subTest(value=value):
                result = analyze_reciprocity(self.matrix(
                    f"A,B,{value}\nB,A,visa-free\nA,C,eta\nA,A,N/A\nB,C,{value}\nC,B,visa-required"))
                self.assertEqual(result["excluded_pairs"], 3)
                self.assertEqual(result["unordered_pairs"], 0)
                self.assertEqual(result["mutual_restricted"] + result["asymmetric_accessible"], 0)

    def test_unresolved_status_overrides_provisional_category(self):
        self.matrix("A,B,eta,under-review\nB,A,visa-free,verified", extra=",verification_status")
        self.assertEqual(analyze_reciprocity(self.a)["excluded_pairs"], 1)

    def test_conflicting_duplicates_rejected_in_both_orders(self):
        for x, y in [("eta", "e-visa"), ("e-visa", "eta")]:
            self.matrix(f"A,B,{x}\nB,A,eta\nA,B,{y}")
            with self.assertRaisesRegex(ValueError, "conflicting"):
                analyze_reciprocity(self.a)
            with self.assertRaisesRegex(ValueError, "conflicting"):
                diff_matrices(self.a, self.a)

    def test_identical_duplicate_does_not_double_count(self):
        result = analyze_reciprocity(self.matrix("A,B,eta\nB,A,visa-free\nA,B,eTA"))
        self.assertEqual(result["broad_reciprocal_accessible"], 1)

    def test_invalid_matrix_data_rejected(self):
        for row in ("A,B,typo", "A,,eta", "A,B", "A,B,eta,unexpected"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                analyze_reciprocity(self.matrix(row))

    def test_stay_change_and_verification_only(self):
        extra = ",stay_days,last_updated,last_checked"
        self.matrix("A,B,Visa-Free,90,2026-12-01,2026-12-01", self.a, extra)
        self.matrix("A,B,visa-free,90,2026-12-01,2026-12-25", self.b, extra)
        self.assertEqual(diff_matrices(self.a, self.b), [])
        self.matrix("A,B,visa-free,30,2026-12-21,2026-12-25", self.b, extra)
        changes = diff_matrices(self.a, self.b)
        self.assertEqual(len(changes), 1)
        self.assertIn("stay_days=90", changes[0][2])
        self.assertIn("stay_days=30", changes[0][3])
        self.assertIn("last_updated=2026-12-21", changes[0][3])
        self.assertNotIn("last_checked", changes[0][3])

    def test_route_changes(self):
        self.matrix("A,B,eta\nB,A,visa-free")
        self.matrix("A,B,e-visa\nC,A,visa-required", self.b)
        self.assertEqual(diff_matrices(self.a, self.b), [
            ("A", "B", "eTA", "e-Visa"), ("B", "A", "Visa-Free", "<MISSING>"),
            ("C", "A", "<MISSING>", "Visa Required")])

    def test_ranking_addition_removal_and_rank_only(self):
        self.ranking("A,Alpha,1,2,3,4,5")
        self.ranking("A,Alpha,1,2,3,4,5\nB,Beta,2,2,3,4,4", self.b)
        for old, new, expected in [(self.a, self.b, "added"), (self.b, self.a, "removed")]:
            a, b = diff_rankings(old, new)
            self.assertEqual(a["changed_fields"], {})
            self.assertEqual(abs(a["rank_delta"]), 1)
            self.assertEqual(b["status"], expected)
            self.assertIsNone(b["rank_delta"])
            self.assertIsNone(b["score_delta"])

    def test_score_neutral_changes(self):
        self.ranking("A,Alpha,1,2,3,4,5")
        self.ranking("A,Alpha,1,2,3,5,4", self.b)
        change, = diff_rankings(self.a, self.b)
        self.assertEqual((change["rank_delta"], change["score_delta"]), (0, 0))
        self.assertEqual(change["changed_fields"], {"e_visa": (4, 5), "visa_required": (5, 4)})

    def test_duplicate_ranking_code(self):
        self.ranking("A,Alpha,1,2,3,4,5\nA,Alpha,1,2,3,5,4")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            diff_rankings(self.a, self.a)


if __name__ == "__main__":
    unittest.main()
