#!/usr/bin/env python3
"""Create a deterministic archive from repository inputs recorded by LaTeX."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GRAPHICS_PATTERN = re.compile(
    r"\\(?:AccessibleImage|DecorativeImage|AccessibleSvg|DecorativeSvg)"
    r"(?:\[[^\]]*\])?(?:\{[^{}]*\})?\{([^{}]+)\}"
)
BIBLIOGRAPHY_PATTERN = re.compile(r"\\bibliography\{([^{}]+)\}")


def local_inputs(fls: Path, root: Path) -> set[Path]:
    inputs: set[Path] = set()
    for line in fls.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith("INPUT "):
            continue
        raw_path = Path(line[6:])
        path = raw_path if raw_path.is_absolute() else root / raw_path
        try:
            resolved = path.resolve(strict=True)
            resolved.relative_to(root)
        except (FileNotFoundError, ValueError):
            continue
        relative = resolved.relative_to(root)
        if relative.parts[0] in {".git", "build", "svg-inkscape"}:
            continue
        if resolved.is_file():
            inputs.add(resolved)
    return inputs


def referenced_graphics(inputs: set[Path], root: Path) -> set[Path]:
    referenced: set[Path] = set()
    for source in inputs:
        if source.suffix not in {".tex", ".sty"}:
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        for match in GRAPHICS_PATTERN.finditer(text):
            candidate = (root / match.group(1)).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                continue
            if candidate.is_file():
                referenced.add(candidate)
        for match in BIBLIOGRAPHY_PATTERN.finditer(text):
            for bibliography in match.group(1).split(","):
                candidate = root / bibliography.strip()
                if candidate.suffix != ".bib":
                    candidate = candidate.with_suffix(".bib")
                candidate = candidate.resolve()
                try:
                    candidate.relative_to(root)
                except ValueError:
                    continue
                if candidate.is_file():
                    referenced.add(candidate)
    return referenced


def create_bundle(fls: Path, output: Path, root: Path = ROOT) -> list[Path]:
    root = root.resolve()
    inputs = local_inputs(fls, root)
    inputs.update(referenced_graphics(inputs, root))
    for required in (root / ".latexmkrc",):
        if required.is_file():
            inputs.add(required)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(inputs, key=lambda item: item.relative_to(root).as_posix()):
            relative = path.relative_to(root)
            info = zipfile.ZipInfo(relative.as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    return sorted(inputs)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fls", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    inputs = create_bundle(args.fls, args.output)
    print(f"overleaf-bundle: wrote {args.output} with {len(inputs)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
