import sys, unittest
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

if __name__ == "__main__":
    unittest.main()
