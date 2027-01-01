"""Only fictional names and fixtures. Run without any real dataset files."""
import hashlib
import json
import sys
import unittest
import zipfile
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
import check_passport_data as pr
from compare_passports import compare


def fixture():
    names = {"XA":"North Example","XB":"South Example"}
    return [dict(year=2026,passport_code=a,passport=names[a],destination_code=b,
                 destination=names[b],score_group=g,source_label=note,mobility_point=point)
            for a,b,g,note,point in [
                ("XA","XB","visa_free","No additional label",1),
                ("XB","XA","visa_required","eVisa",0)]]


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        # Two fictional passports exchange ranks between year-end and the snapshot.
        self.data = {"D1": fixture(), "D2": [], "D3": [], "D4": []}
        for row in self.data["D1"]:
            row["year"] = 2027
            code = row["passport_code"]
            score = row["mobility_point"]
            self.data["D2"].extend([
                dict(year=2027, list_id="global", code=code, country=row["passport"],
                     global_rank=2-score, mobility_score=score),
                dict(year=2027, list_id="welcoming", code=code, access_count=1-score),
            ])
            for year in range(2020, 2027):
                self.data["D4"].append(dict(year=year, code=code, country=row["passport"],
                                            global_rank=1+score, mobility_score=1-score))
        self.data["D3"].append(dict(year=2027, code_a="XA", code_b="XB",
                                    visa_free_direction="a_to_b", mobility_direction="a_to_b"))

    def test_snapshot_compared_with_last_annual_result(self):
        result = compare(self.data, "XB", "XA")
        self.assertEqual((result["start_year"], result["end_year"], result["end_source"]), (2026, 2027, "D2"))
        a = result["passports"]["XA"]
        self.assertEqual((a["places_gained"], a["score_change"], a["inbound_access_2027"]), (1, 1, 0))
        self.assertEqual(result["routes_2027"]["XB_to_XA"]["mobility_point"], 0)
        self.assertEqual(result["pair_2027"]["visa_free_direction"], "a_to_b")
        self.assertEqual(max(row["year"] for row in self.data["D4"]), 2026)

    def test_earlier_window_does_not_redate_routes(self):
        result = compare(self.data, "XA", "XB", 2020, 2026)
        self.assertEqual(result["end_source"], "D4")
        self.assertEqual(result["passports"]["XA"]["end_score"], 0)
        self.assertIn("routes_2027", result)
        self.assertNotIn("routes_2026", result)

    def test_archive_defaults_and_keys(self):
        for key in ("D1", "D2", "D3"):
            for row in self.data[key]:
                row["year"] = 2026
        result = compare(self.data, "XA", "XB")
        self.assertEqual((result["start_year"], result["end_year"]), (2025, 2026))
        self.assertIn("pair_2026", result)
        self.assertIn("inbound_access_2026", result["passports"]["XB"])
        with self.assertRaises(ValueError):
            compare(self.data, "XA", "XB", 2026, 2027)

    def test_mixed_snapshot_years(self):
        for key in ("D1", "D2", "D3"):
            with self.subTest(table=key):
                self.data[key][-1]["year"] = 2026
                with self.assertRaisesRegex(ValueError, key):
                    pr.verify(self.data)
                self.data[key][-1]["year"] = 2027

    def test_unexpected_edition(self):
        with self.assertRaisesRegex(ValueError, "expected 2026"):
            pr.verify(self.data, 2026)
        for row in self.data["D1"]:
            row["year"] = 2028
        with patch.object(pr, "SNAPSHOT_YEARS", (2026, 2027)), self.assertRaisesRegex(ValueError, "unsupported"):
            pr.verify(self.data)

    def test_rollover_keeps_earlier_editions_and_checks_each_archive(self):
        rows = self.data["D4"]

        def digest():
            text = "year,code,country,global_rank,mobility_score\n"
            for row in sorted(rows, key=lambda r: (r["year"], r["code"])):
                text += "{year},{code},{country},{global_rank},{mobility_score}\n".format(**row)
            return hashlib.sha256(text.encode()).hexdigest()

        with patch.dict(pr.YEAR_END, {2026: digest()}, clear=True), \
             patch.object(pr, "SNAPSHOT_YEARS", (2026, 2027, 2028)):
            extra = [dict(row, year=2027) for row in rows if row["year"] == 2026]
            rows.extend(extra)
            pr.YEAR_END[2027] = digest()
            pr.check_archive(rows)
            self.assertNotIn("snapshot_year", compare(self.data, "XA", "XB"))
            del rows[-2:]
            pr.check_archive(rows)
            self.assertEqual(compare(self.data, "XA", "XB")["end_source"], "D2")
            for key in ("D1", "D2", "D3"):
                for row in self.data[key]:
                    row["year"] = 2028
            with self.assertRaisesRegex(ValueError, "D4"):
                compare(self.data, "XA", "XB")
            rows.extend(extra)
            result = compare(self.data, "XA", "XB")
            self.assertEqual((result["start_year"], result["end_year"]), (2027, 2028))
            rows[-1]["mobility_score"] += 1
            with self.assertRaisesRegex(ValueError, "2020–2027"):
                pr.check_archive(rows)
            rows[0]["mobility_score"] += 1
            pr.YEAR_END[2027] = digest()
            with self.assertRaisesRegex(ValueError, "2020–2026"):
                pr.check_archive(rows)

    def test_invalid_comparison(self):
        for args in [("XA", "XA", 2026, 2027), ("XA", "XZ", 2026, 2027),
                     ("XA", "XB", 2027, 2027), ("XA", "XB", 2026, 2028)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                compare(self.data, *args)

    def test_substitute_history_rejected(self):
        with self.assertRaisesRegex(ValueError, "D4 differs"):
            pr.check_archive(self.data["D4"])


class LayoutTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.direct = self.base / "example.parquet"
        self.nested = self.base / "data" / "example.parquet"

    def test_year_end_registry_keeps_original_and_disallows_gaps(self):
        catalog = {"datasets": [{"id": "D4", "csv": {"sha256": "a" * 64}}]}
        (self.base / "datasets.json").write_text(json.dumps(catalog), encoding="utf-8")
        entries = [{"year": 2026, "d4_csv_sha256": "a" * 64},
                   {"year": 2027, "d4_csv_sha256": "b" * 64}]

        def read():
            path = self.base / "editions.json"
            path.write_text(json.dumps({"year_end": entries}), encoding="utf-8")
            return pr.year_end_hashes(self.base)

        self.assertEqual(read(), {2026: "a" * 64, 2027: "b" * 64})
        with patch.dict(entries[0], d4_csv_sha256="c" * 64), self.assertRaisesRegex(ValueError, "datasets.json"):
            read()
        for change in ({"year": 2026}, {"year": 2028}, {"d4_csv_sha256": "bad"}):
            with patch.dict(entries[1], change), self.assertRaises(ValueError):
                read()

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
