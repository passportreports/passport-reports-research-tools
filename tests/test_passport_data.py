"""Only fictional names and fixtures. Run without any real dataset files."""
import sys
import unittest
import zipfile
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
import check_passport_data as pr


def fixture():
    names = {"XA":"North Example","XB":"South Example"}
    return [dict(year=2026,passport_code=a,passport=names[a],destination_code=b,
                 destination=names[b],score_group=g,source_label=note,mobility_point=point)
            for a,b,g,note,point in [
                ("XA","XB","visa_free","No additional label",1),
                ("XB","XA","visa_required","eVisa",0)]]


class LayoutTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.direct = self.base / "example.parquet"
        self.nested = self.base / "data" / "example.parquet"

    def test_published_layout(self):
        self.direct.touch()
        self.assertEqual(pr.one_file(self.base, "parquet"), self.direct)

    def test_legacy_layout(self):
        self.nested.parent.mkdir()
        self.nested.touch()
        self.assertEqual(pr.one_file(self.base, "parquet"), self.nested)

    def test_legacy_copy_must_match(self):
        self.nested.parent.mkdir()
        self.direct.write_bytes(b"first")
        self.nested.write_bytes(b"first")
        self.assertEqual(pr.one_file(self.base, "parquet"), self.direct)
        self.nested.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "found 2"):
            pr.one_file(self.base, "parquet")

    def test_missing_parquet(self):
        with self.assertRaisesRegex(ValueError, "found 0"):
            pr.one_file(self.base, "parquet")

    def test_ambiguous_parquet(self):
        self.direct.touch()
        (self.base / "other.parquet").touch()
        with self.assertRaisesRegex(ValueError, "found 2"):
            pr.one_file(self.base, "parquet")

    def test_csv_dictionary(self):
        (self.base / "dictionary.csv").touch()
        table = self.base / "example.csv"
        table.touch()
        self.assertEqual(pr.one_file(self.base, "csv"), table)

    def test_extracted_root(self):
        for name in ("Kaggle", "Hugging-Face"):
            (self.base / name).mkdir()
        with patch.object(pr, "_read_tables") as read:
            pr.read_tables(self.base)
            read.assert_called_once_with(self.base / "Kaggle", self.base / "Hugging-Face")

    def test_zip_is_read_in_place(self):
        archive = self.base / "release.zip"
        with zipfile.ZipFile(archive, "w") as out:
            out.writestr("Kaggle/D1/table.csv", "name")
            out.writestr("Hugging-Face/D1/table.parquet", b"sample")

        def inspect(csv, parquet):
            self.assertEqual(pr.one_file(csv / "D1", "csv").read_bytes(), b"name")
            self.assertEqual(pr.one_file(parquet / "D1", "parquet").read_bytes(), b"sample")

        with patch.object(pr, "_read_tables", side_effect=inspect) as read:
            pr.read_tables(archive)
            read.assert_called_once()
        self.assertEqual(list(self.base.iterdir()), [archive])
        with self.assertRaisesRegex(ValueError, "already includes"):
            pr.read_tables(archive, self.base)


class CheckTests(unittest.TestCase):
    def test_tied_profiles(self):
        self.assertEqual(pr.dense({"XA":(5,4,0,1),"XB":(5,4,0,1),"XC":(5,3,2,0)}),{"XA":1,"XB":1,"XC":2})

    def test_eta_breaks_tie(self):
        self.assertEqual(pr.dense({"XA":(5,3,1,1),"XB":(5,3,2,0)})["XB"],1)

    def test_restriction_order(self):
        self.assertEqual(pr.dense({"XA":(5,3,1,1),"XB":(5,3,2,0)},False)["XA"],1)

    def test_duplicate(self):
        m = fixture()
        with self.assertRaises(ValueError):
            pr.routes_check(m + m[:1])

    def test_missing(self):
        with self.assertRaises(ValueError):
            pr.routes_check(fixture()[:1])

    def test_self(self):
        m = fixture()
        m[0]["destination_code"] = "XA"
        with self.assertRaises(ValueError):
            pr.routes_check(m)

    def test_evisa_alone(self):
        m = fixture()
        m[1]["mobility_point"] = 1
        with self.assertRaises(ValueError):
            pr.routes_check(m)

    def test_arrival_option(self):
        m = fixture()
        m[1].update(score_group="visa_on_arrival",source_label="eVisa Also Available",mobility_point=1)
        _,routes,_,_ = pr.routes_check(m)
        row = dict(code_a="XA",code_b="XB",visa_free_direction="a_to_b",mobility_direction="both")
        self.assertEqual(pr.reciprocity_check([row],routes)["mobility_direction"]["both"],1)

    def test_inverted_direction(self):
        _,routes,_,_ = pr.routes_check(fixture())
        row = dict(code_a="XA",code_b="XB",visa_free_direction="b_to_a",mobility_direction="b_to_a")
        with self.assertRaises(ValueError):
            pr.reciprocity_check([row],routes)

    def test_falling_score_improving_rank(self):
        self.assertEqual(pr.yearly_changes({(1,"XA"):(4,9),(2,"XA"):(2,8)},1,2)["XA"],(2,-1))

    def test_unmatched_years(self):
        with self.assertRaises(ValueError):
            pr.yearly_changes({(1,"XA"):(1,1),(2,"XB"):(1,1)},1,2)

    def test_unknown_label(self):
        m = fixture()
        m[0]["source_label"] = "Entry not permitted"
        with self.assertRaises(ValueError):
            pr.routes_check(m)


if __name__ == "__main__":
    unittest.main()
