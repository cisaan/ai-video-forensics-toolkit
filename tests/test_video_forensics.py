"""Regression checks for privacy-safe initial-review reports."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import video_forensics


class VideoForensicsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.file = self.root / "case-secret-name.mp4"
        self.file.write_bytes(b"synthetic media")

    def tearDown(self):
        self.temp.cleanup()

    def test_report_does_not_include_absolute_input_path(self):
        details = video_forensics.file_details(self.file)
        self.assertNotIn("path", details)
        self.assertEqual(details["name"], self.file.name)
        self.assertNotIn(str(self.root), json.dumps(details))

    def test_ffprobe_is_not_called_by_default(self):
        output = self.root / "reports"
        with patch("sys.argv", ["video_forensics.py", str(self.file), "--output-dir", str(output)]):
            with patch("src.video_forensics.collect_ffprobe") as collect:
                with contextlib.redirect_stdout(io.StringIO()):
                    video_forensics.main()
                collect.assert_not_called()
        report = json.loads((output / "case-secret-name_report.json").read_text())
        self.assertFalse(report["ffprobe"]["available"])
        self.assertIn("not requested", report["ffprobe"]["reason"])

    def test_ffprobe_requires_explicit_opt_in(self):
        output = self.root / "reports"
        with patch("sys.argv", ["video_forensics.py", str(self.file), "--output-dir", str(output), "--ffprobe"]):
            with patch("src.video_forensics.collect_ffprobe", return_value={"available": True, "data": {}}) as collect:
                with contextlib.redirect_stdout(io.StringIO()):
                    video_forensics.main()
                collect.assert_called_once_with(self.file)

    def test_filename_is_escaped_and_metadata_fence_cannot_be_closed(self):
        malicious_name = "case`] [click](https://example.invalid).mp4"
        report = {
            "file": {
                "name": malicious_name,
                "size_bytes": 1,
                "modified_utc": "2026-01-01T00:00:00+00:00",
                "sha256": "a" * 64,
            },
            "limitations": [],
            "ffprobe": {"text": "```\n# injected heading"},
        }
        rendered = video_forensics.markdown_report(report)
        self.assertNotIn("](https://example.invalid)", rendered)
        self.assertIn("````json", rendered)
        self.assertIn("```\n# injected heading", rendered)


if __name__ == "__main__":
    unittest.main()
