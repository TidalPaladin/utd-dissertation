from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "audit_pdf_accessibility", ROOT / "scripts" / "audit_pdf_accessibility.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


INFO = """Title: Test
Tagged: yes
Suspects: no
Page size: 612 x 792 pts (letter)
PDF version: 2.0
"""
STRUCTURE = """H1 (block)
 Figure <1> [\"A useful diagram.\"]
 Table
  TR
   TH
   TH
  TR
   TD
   TD
"""


class AccessibilityAuditTest(unittest.TestCase):
    def test_accepts_tagged_figure_and_table(self) -> None:
        self.assertEqual(module.audit_outputs(INFO, STRUCTURE), [])

    def test_accepts_document_without_figures_or_tables(self) -> None:
        self.assertEqual(module.audit_outputs(INFO, "H1 (block)\n"), [])

    def test_accepts_figure_without_table(self) -> None:
        structure = 'H1 (block)\n Figure <1> ["A useful diagram."]\n'
        self.assertEqual(module.audit_outputs(INFO, structure), [])

    def test_accepts_table_without_figure(self) -> None:
        structure = """H1 (block)
 Table
  TR
   TH
  TR
   TD
"""
        self.assertEqual(module.audit_outputs(INFO, structure), [])

    def test_rejects_missing_figure_alt_and_table_headers(self) -> None:
        structure = """H1
 Figure
 Table
  TR
   TD
"""
        errors = module.audit_outputs(INFO, structure)
        self.assertTrue(any("alternate description" in error for error in errors))
        self.assertTrue(any("lacks TH" in error for error in errors))

    def test_rejects_missing_expected_figure_and_table_tags(self) -> None:
        errors = module.audit_outputs(
            INFO,
            "H1 (block)\n",
            expected_figures=1,
            expected_tables=1,
        )

        self.assertTrue(any("expected at least 1 Figure" in error for error in errors))
        self.assertTrue(any("expected at least 1 Table" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
