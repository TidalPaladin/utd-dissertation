from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MakefileTest(unittest.TestCase):
    def test_pdf_prerequisites_include_nested_manuscript_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            nested_chapter = root / "chapters" / "papers" / "example" / "chapter.tex"
            figure = root / "figures" / "result.svg"
            nested_chapter.parent.mkdir(parents=True)
            figure.parent.mkdir()
            nested_chapter.write_text("Nested chapter.\n", encoding="utf-8")
            figure.write_text("<svg/>\n", encoding="utf-8")
            helper = root / "print-inputs.mk"
            helper.write_text(
                f"include {ROOT / 'Makefile'}\n"
                "print-source-files:\n"
                "\t@printf '%s\\n' $(SOURCE_FILES)\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                ["make", "--silent", "--file", str(helper), "print-source-files"],
                cwd=root,
                check=True,
                text=True,
                capture_output=True,
            )

        source_files = set(result.stdout.splitlines())
        self.assertIn("chapters/papers/example/chapter.tex", source_files)
        self.assertIn("figures/result.svg", source_files)


if __name__ == "__main__":
    unittest.main()
