from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "audit_pdf_links", ROOT / "scripts" / "audit_pdf_links.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class LinkAuditTest(unittest.TestCase):
    def test_extracts_aggregate_citation_and_bibliography_keys(self) -> None:
        citations, bibliography = module.citation_sets(
            "\\citation{alpha,beta}\n\\bibcite{alpha}{{1}{2026}}{{A}}{{}}\n"
        )
        self.assertEqual(citations, {"alpha", "beta"})
        self.assertEqual(bibliography, {"alpha"})


if __name__ == "__main__":
    unittest.main()
