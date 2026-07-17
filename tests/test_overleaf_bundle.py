from __future__ import annotations

import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "create_overleaf_bundle", ROOT / "scripts" / "create_overleaf_bundle.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class OverleafBundleTest(unittest.TestCase):
    def test_includes_recorded_sources_and_referenced_svg_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "figures").mkdir()
            (root / ".latexmkrc").write_text("", encoding="utf-8")
            (root / "main.tex").write_text(
                "\\AccessibleSvg{Description}{figures/used.svg}\n"
                "\\DecorativeSvg{figures/decorative.svg}\n"
                "\\bibliography{references}\n",
                encoding="utf-8",
            )
            (root / "references.bib").write_text("", encoding="utf-8")
            (root / "figures" / "used.svg").write_text("<svg/>", encoding="utf-8")
            (root / "figures" / "decorative.svg").write_text("<svg/>", encoding="utf-8")
            (root / "figures" / "unused.svg").write_text("<svg/>", encoding="utf-8")
            fls = root / "document.fls"
            fls.write_text(f"INPUT {root / 'main.tex'}\n", encoding="utf-8")
            output = root / "bundle.zip"
            module.create_bundle(fls, output, root)
            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
        self.assertIn("main.tex", names)
        self.assertIn("figures/used.svg", names)
        self.assertIn("figures/decorative.svg", names)
        self.assertIn("references.bib", names)
        self.assertNotIn("figures/unused.svg", names)


if __name__ == "__main__":
    unittest.main()
