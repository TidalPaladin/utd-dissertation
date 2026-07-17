from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "oge"
SPEC = importlib.util.spec_from_file_location(
    "check_oge_guidance", ROOT / "scripts" / "check_oge_guidance.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class OgeGuidanceTest(unittest.TestCase):
    def test_recorded_pages_pass_against_local_fixtures(self) -> None:
        fixture_by_name = {
            "landing": "landing.html",
            "formatting guide": "formatting-guide.html",
            "submission guide": "submission-guide.html",
            "doctoral checklist": "doctoral-checklist.html",
        }
        fixture_by_url = {
            module.PAGES[name][0]: (FIXTURES / filename).read_bytes()
            for name, filename in fixture_by_name.items()
        }

        messages, errors = module.check_pages(fixture_by_url.__getitem__)

        self.assertEqual(errors, [])
        self.assertEqual(len(messages), len(module.PAGES))

    def test_marker_check_is_case_insensitive(self) -> None:
        self.assertEqual(
            module.missing_markers("REVISED JUNE 2026", ("Revised June 2026",)), []
        )

    def test_marker_check_reports_missing_text(self) -> None:
        self.assertEqual(module.missing_markers("current", ("expected",)), ["expected"])

    def test_hash_is_stable(self) -> None:
        self.assertEqual(
            module.sha256(b"test"),
            "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
        )

    def test_committed_class_matches_official_hash(self) -> None:
        self.assertEqual(
            module.sha256((ROOT / "utdthesis.cls").read_bytes()), module.CLASS_HASH
        )


if __name__ == "__main__":
    unittest.main()
