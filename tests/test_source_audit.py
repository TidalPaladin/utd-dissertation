from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "audit_source", ROOT / "scripts" / "audit_source.py"
)
assert SPEC and SPEC.loader
audit_source = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_source)


class SourceAuditTest(unittest.TestCase):
    def test_starter_passes_normal_audit_and_fails_strict_markers(self) -> None:
        self.assertEqual(audit_source.audit_sources(ROOT), [])
        strict_errors = audit_source.audit_sources(ROOT, strict=True)
        self.assertEqual(len(strict_errors), 1)
        self.assertIn("TEMPLATE-TODO", strict_errors[0])

    def test_abstract_count_handles_commands(self) -> None:
        text = r"\begin{abstract}One \emph{two} \cite{key} three.\end{abstract}"
        self.assertEqual(audit_source.abstract_word_count(text), 3)

    def test_completed_template_passes_strict_audit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            frontmatter = root / "frontmatter"
            chapters = root / "chapters"
            frontmatter.mkdir()
            chapters.mkdir()
            (root / "main.tex").write_text(
                "\\DocumentMetadata{lang=en-US,pdfversion=2.0,tagging=on}\n"
                "\\signaturepage\\maketitle\n"
                "\\input{frontmatter/acknowledgments.tex}\n"
                "\\input{frontmatter/abstract.tex}\n"
                "\\tableofcontents\\listoffigures\\listoftables\\mainmatter\n"
                "\\input{chapters/introduction.tex}\n"
                "\\input{chapters/conclusion.tex}\n"
                "\\begin{thesisbib}\\end{thesisbib}\n"
                "\\input{frontmatter/biographical-sketch.tex}\n"
                "\\input{frontmatter/curriculum-vitae.tex}\n",
                encoding="utf-8",
            )
            (frontmatter / "abstract.tex").write_text(
                "\\begin{abstract}A completed abstract.\\end{abstract}\n",
                encoding="utf-8",
            )
            for path in (
                frontmatter / "acknowledgments.tex",
                frontmatter / "biographical-sketch.tex",
                frontmatter / "curriculum-vitae.tex",
                chapters / "introduction.tex",
                chapters / "conclusion.tex",
            ):
                path.write_text("Completed content.\n", encoding="utf-8")

            self.assertEqual(audit_source.audit_sources(root, strict=True), [])

    def test_rejects_raw_graphics_and_unlabelled_tikz(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "frontmatter").mkdir()
            (root / "chapters").mkdir()
            (root / "main.tex").write_text(
                "\\DocumentMetadata{lang=en-US,pdfversion=2.0,tagging=on}\n"
                "\\signaturepage\\maketitle\n"
                "frontmatter/acknowledgments.tex frontmatter/abstract.tex\n"
                "\\tableofcontents\\listoffigures\\listoftables\\mainmatter\n"
                "chapters/introduction.tex chapters/conclusion.tex\n"
                "\\begin{thesisbib}\n"
                "frontmatter/biographical-sketch.tex\n"
                "frontmatter/curriculum-vitae.tex\n"
                "\\begin{abstract}Brief text.\\end{abstract}\n"
                "\\includegraphics{bad.pdf}\n"
                "\\begin{table}bad\\end{table}\n"
                "\\begin{tikzpicture}\\draw (0,0)--(1,1);\\end{tikzpicture}\n",
                encoding="utf-8",
            )
            errors = audit_source.audit_sources(root)
        self.assertTrue(any("accessible graphics wrapper" in error for error in errors))
        self.assertTrue(any("AccessibleTable" in error for error in errors))
        self.assertTrue(any("TikZ picture needs" in error for error in errors))

    def test_rejects_committee_honorifics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "frontmatter").mkdir()
            (root / "chapters").mkdir()
            for relative in (
                "frontmatter/abstract.tex",
                "frontmatter/acknowledgments.tex",
                "frontmatter/biographical-sketch.tex",
                "frontmatter/curriculum-vitae.tex",
                "chapters/introduction.tex",
                "chapters/literature-review.tex",
                "chapters/methods-and-results.tex",
                "chapters/conclusion.tex",
            ):
                source = ROOT / relative
                destination = root / relative
                destination.write_text(
                    source.read_text(encoding="utf-8"), encoding="utf-8"
                )
            main = (
                (ROOT / "main.tex")
                .read_text(encoding="utf-8")
                .replace(
                    r"\committeemember*{Supervising Professor}",
                    r"\committeemember*{Dr. Supervising Professor}",
                )
            )
            (root / "main.tex").write_text(main, encoding="utf-8")

            errors = audit_source.audit_sources(root)

        self.assertTrue(any("committee member honorific" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
