"""Offline D2 file checks and publication metadata tests."""
import hashlib
import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check_catalog import ROOT, check_editions
from src.check_rankings import HUGGING_FACE, KAGGLE, check_releases, verify_file


class RankingTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.entry = {"snapshot_date": "2027-02-01", "source_version": "fixture", "version": "1.0", "files": {}}
        self.files = self.entry["files"]
        self.index = {
            "monthly": {"datasets": ["D2"], "releases": [self.entry]},
            "source_checks": [{"checked_on": "2027-02-01", "source_version": "fixture"}],
            "year_end": [{"year": 2026}],
        }
        for fmt in ("csv", "parquet"):
            name = f"passport-rankings-2027-02.{fmt}"
            content = f"Fictional {fmt} data".encode()
            (self.root / name).write_bytes(content)
            url = (KAGGLE + "/versions/2" if fmt == "csv"
                   else HUGGING_FACE + "/resolve/" + "a" * 40 + "/" + name)
            self.files[fmt] = {"filename": name, "url": url, "published_on": "2027-02-03",
                               "sha256": hashlib.sha256(content).hexdigest()}

    def test_each_format_alone_and_together(self):
        for fmt, file in list(self.files.items()):
            path = self.root / file["filename"]
            self.assertEqual(verify_file(path, "2027-02", self.index)["format"], fmt)
            with patch.dict(self.files, {fmt: file}, clear=True):
                self.assertEqual(verify_file(path, "2027-02", self.index)["dataset"], "D2")
                other = "csv" if fmt == "parquet" else "parquet"
                with self.assertRaisesRegex(ValueError, "format"):
                    verify_file(path.with_suffix("." + other), "2027-02", self.index)

    def test_unpublished_and_mismatched_files(self):
        path = self.root / self.files["csv"]["filename"]
        with patch.dict(self.index["monthly"], {"releases": []}):
            self.assertEqual(check_releases(self.index), {})
            with self.assertRaisesRegex(ValueError, "No D2 download"):
                verify_file(path, "2027-02", self.index)
        with self.assertRaisesRegex(ValueError, "No D2 download"):
            verify_file(path, "2027-03", self.index)
        path.write_bytes(b"altered")
        with self.assertRaisesRegex(ValueError, "checksum"):
            verify_file(path, "2027-02", self.index)

    def test_scope_dates_and_source(self):
        for edit in ({"datasets": ["D1", "D2"]}, {"releases": [self.entry, self.entry]}):
            with patch.dict(self.index["monthly"], edit), self.assertRaises(ValueError):
                check_releases(self.index)
        for edit in ({"snapshot_date": "2027-02-02"}, {"source_version": "other"},
                     {"version": ""}, {"files": {}}, {"files": {"zip": {}}}):
            with patch.dict(self.entry, edit), self.assertRaises(ValueError):
                check_releases(self.index)

    def test_same_kaggle_version_in_two_months(self):
        self.index["source_checks"].append({"checked_on": "2027-03-01", "source_version": "fixture"})
        csv = dict(self.files["csv"], filename="passport-rankings-2027-03.csv", published_on="2027-03-01")
        self.index["monthly"]["releases"].append(dict(self.entry, snapshot_date="2027-03-01", files={"csv": csv}))
        with self.assertRaisesRegex(ValueError, "two months"):
            check_releases(self.index)
        csv["url"] = KAGGLE + "/versions/3"
        self.assertEqual(list(check_releases(self.index)), ["2027-02", "2027-03"])

    def test_pinned_files(self):
        for fmt, file in self.files.items():
            url = file["url"]
            floating = url.split("/versions")[0] if fmt == "csv" else url.replace("a" * 40, "main")
            archive = url.replace("rankings/", "rankings-2026/")
            for edit in ({"url": floating}, {"url": url.replace("passportreports", "other")},
                         {"url": archive},
                         {"filename": "other.csv"}, {"published_on": "2027-01-31"}, {"sha256": "abc"}):
                with patch.dict(file, edit), self.assertRaises(ValueError):
                    check_releases(self.index)


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.index = json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))
        self.docs = (ROOT / "README.md").read_text(encoding="utf-8")
        self.guide = (ROOT / "RESEARCH.md").read_text(encoding="utf-8")
        self.archive = json.loads((ROOT / "datasets.json").read_text(encoding="utf-8"))
        self.citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")

    def check(self):
        check_editions(self.index, self.docs, self.guide, self.archive, self.citation)

    def test_source_check_without_a_new_download(self):
        checks = self.index["source_checks"]
        day = date.fromisoformat(checks[-1]["checked_on"]) + timedelta(days=1)
        checks.append(dict(checks[-1], checked_on=day.isoformat(), source_version="unpublished"))
        self.check()

    def test_wrong_data_revision(self):
        self.guide = self.guide.replace(HUGGING_FACE + "/tree/", HUGGING_FACE + "/tree/incorrect")
        with self.assertRaisesRegex(ValueError, "Hugging Face citation"):
            self.check()

    def test_wrong_space_revision(self):
        revision = self.index["monthly"]["releases"][-1]["space_revision"]
        self.guide = self.guide.replace(revision, "0" * 40)
        with self.assertRaisesRegex(ValueError, "Dated catalog"):
            self.check()
