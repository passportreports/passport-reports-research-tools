"""Synthetic monthly checks. The manifest tests do not need PyArrow."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import check_month as monthly
import check_passport_data as pr


class MonthTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / "release.json"
        self.data = {"snapshot_date": "2027-02-01", "source_version": "example-v1", "datasets": {}}
        self.tables = {"D4": [{"year": 2026}]}
        for key in ("D1", "D2", "D3"):
            self.tables[key] = [{"year": 2027}]
            item = self.data["datasets"][key] = {}
            for subdir, ext in (("Kaggle", "csv"), ("Hugging-Face", "parquet")):
                path = self.root / subdir / key / ("example." + ext)
                path.parent.mkdir(parents=True)
                payload = f"Fictional February {key} {ext}".encode()
                path.write_bytes(payload)
                item[ext + "_sha256"] = hashlib.sha256(payload).hexdigest()

    def check(self, month="2027-02"):
        self.manifest.write_text(json.dumps(self.data), encoding="utf-8")
        return monthly.check_month(self.root, month)

    def test_matches_then_runs_annual_checks(self):
        with patch.object(monthly, "read_tables", return_value=self.tables), \
             patch.object(monthly, "verify", return_value={}) as verify:
            result = self.check()
            verify.assert_called_once_with(self.tables, 2027)
            self.assertEqual(result["source_version"], "example-v1")
            self.assertEqual(result["snapshot_date"], "2027-02-01")
            verify.side_effect = ValueError("D4 differs")
            with self.assertRaisesRegex(ValueError, "D4 differs"):
                self.check()

    def test_wrong_period(self):
        for month in ("2027-2", "2027-13", "2027-03", "2028-02", "2026-02"):
            with self.subTest(month=month), self.assertRaises(ValueError):
                self.check(month)
        self.data["snapshot_date"] = "2027-02-02"
        with self.assertRaisesRegex(ValueError, "snapshot_date"):
            self.check()

    def test_mixed_years(self):
        self.tables["D3"][0]["year"] = 2026
        with patch.object(monthly, "read_tables", return_value=self.tables), \
             self.assertRaisesRegex(ValueError, "D3"):
            self.check()

    def test_month_uses_only_the_previous_year_end(self):
        with patch.dict(pr.YEAR_END, {2026: "a" * 64}, clear=True), \
             patch.object(pr, "SNAPSHOT_YEARS", (2026, 2027, 2028)), \
             patch.object(monthly, "read_tables", return_value=self.tables), \
             patch.object(monthly, "verify", return_value={}):
            with self.assertRaisesRegex(ValueError, "require the 2027 D4"):
                self.check("2028-02")
            pr.YEAR_END[2027] = "b" * 64
            self.check("2027-02")
            self.tables["D4"].append({"year": 2027})
            with self.assertRaisesRegex(ValueError, "must end in 2026"):
                self.check("2027-02")
            self.data["snapshot_date"] = "2028-02-01"
            for key in ("D1", "D2", "D3"):
                self.tables[key][0]["year"] = 2028
            self.assertEqual(self.check("2028-02")["snapshot_date"], "2028-02-01")

    def test_missing_or_conflicting_metadata(self):
        with self.assertRaises(FileNotFoundError):
            monthly.check_month(self.root, "2027-02")
        self.manifest.write_text('{"datasets": {}, "datasets": {}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate field"):
            monthly.check_month(self.root, "2027-02")
        cases = ({"source_version": " "}, {"datasets": {}},
                 {"datasets": dict(self.data["datasets"], D4={})})
        for edit in cases:
            with self.subTest(edit=edit), patch.dict(self.data, edit), self.assertRaises(ValueError):
                self.check()
        for edit in ({"source_version": "other"}, {"snapshot_date": "2027-01-01"},
                     {"csv_sha256": "abc"}, {"parquet_sha256": None}):
            with patch.dict(self.data["datasets"]["D1"], edit), self.assertRaisesRegex(ValueError, "D1"):
                self.check()

    def test_cross_month_files_and_missing_file(self):
        for folder, ext in (("Kaggle", "csv"), ("Hugging-Face", "parquet")):
            path = self.root / folder / "D2" / ("example." + ext)
            original = path.read_bytes()
            path.write_bytes(b"Fictional January data")
            with self.assertRaisesRegex(ValueError, f"D2 {ext} differs"):
                self.check()
            path.unlink()
            with self.assertRaisesRegex(ValueError, "found 0"):
                self.check()
            path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
