from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "audit_pdf_links", ROOT / "scripts" / "audit_pdf_links.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)


class LinkAuditTest(unittest.TestCase):
    def test_extracts_aggregate_citation_and_bibliography_keys(self) -> None:
        citations, bibliography = module.citation_sets(
            "\\citation{alpha,beta}\n\\bibcite{alpha}{{1}{2026}}{{A}}{{}}\n"
        )
        self.assertEqual(citations, {"alpha", "beta"})
        self.assertEqual(bibliography, {"alpha"})

    def test_contents_coverage_accepts_complete_links(self) -> None:
        expected = {".toc": (module.ContentsEntry("Introduction", "chapter.1"),)}
        links = (module.ContentsLink(6, "chapter.1", 9),)

        errors = module.contents_link_errors(
            expected, {".toc": (6, 6)}, links, {"chapter.1": 9}
        )

        self.assertEqual(errors, [])

    def test_contents_entry_filter_omits_levels_below_default_toc_depth(
        self,
    ) -> None:
        entries = (
            module.ContentsEntry("Visible", "subsection.1.2", "subsection"),
            module.ContentsEntry("Hidden", "subsubsection.1.2.1", "subsubsection"),
            module.ContentsEntry("Hidden paragraph", "paragraph.1", "paragraph"),
        )

        visible = module.rendered_contents_entries(".toc", entries)

        self.assertEqual([entry.title for entry in visible], ["Visible"])

    def test_contents_coverage_rejects_missing_entry(self) -> None:
        expected = {".toc": (module.ContentsEntry("Introduction", "chapter.1"),)}

        errors = module.contents_link_errors(
            expected, {".toc": (6, 6)}, (), {"chapter.1": 9}
        )

        self.assertTrue(any("Introduction" in error for error in errors))

    def test_contents_coverage_rejects_wrong_source_page(self) -> None:
        expected = {".toc": (module.ContentsEntry("Introduction", "chapter.1"),)}
        links = (module.ContentsLink(7, "chapter.1", 9),)

        errors = module.contents_link_errors(
            expected, {".toc": (6, 6)}, links, {"chapter.1": 9}
        )

        self.assertTrue(any("Introduction" in error for error in errors))

    def test_contents_coverage_rejects_wrong_destination(self) -> None:
        expected = {".toc": (module.ContentsEntry("Introduction", "chapter.1"),)}
        links = (module.ContentsLink(6, "chapter.2", 10),)

        errors = module.contents_link_errors(
            expected, {".toc": (6, 6)}, links, {"chapter.1": 9}
        )

        self.assertTrue(any("Introduction" in error for error in errors))

    def test_contents_coverage_rejects_wrong_target_page(self) -> None:
        expected = {".toc": (module.ContentsEntry("Introduction", "chapter.1"),)}
        links = (module.ContentsLink(6, "chapter.1", 10),)

        errors = module.contents_link_errors(
            expected, {".toc": (6, 6)}, links, {"chapter.1": 9}
        )

        self.assertTrue(any("target page" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
