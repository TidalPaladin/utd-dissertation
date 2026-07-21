#!/usr/bin/env python3
"""Audit dissertation source for reusable OGE and accessibility invariants."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAX_ABSTRACT_WORDS = 500
WORD_PATTERN = re.compile(r"[A-Za-z0-9]+(?:[.,][0-9]+)*(?:[-'][A-Za-z0-9]+)*")
ABSTRACT_PATTERN = re.compile(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", re.DOTALL)
TIKZ_PATTERN = re.compile(r"\\begin\{tikzpicture\}(?:\s*\[(.*?)\])?", re.DOTALL)
RAW_GRAPHICS_PATTERN = re.compile(r"\\(?:includegraphics|includesvg)\b")
RAW_TABLE_PATTERN = re.compile(r"\\begin\{table\*?\}")
FORMATTING_COMMAND_PATTERN = re.compile(
    r"\\(?:emph|textbf|textit|textrm|textsf|texttt)\{([^{}]*)\}"
)
NON_PROSE_COMMAND_PATTERN = re.compile(
    r"\\(?:cite\w*|ref|pageref|label|url|href)(?:\[[^\]]*\])*\{[^{}]*\}"
)
COMMITTEE_MEMBER_PATTERN = re.compile(r"\\committeemember\*?\s*\{([^{}]+)\}")
COMMITTEE_HONORIFICS = ("Dr", "Prof", "Professor", "Mr", "Mrs", "Ms", "Mx")
COMMITTEE_HONORIFIC_PATTERN = re.compile(
    rf"^(?:{'|'.join(COMMITTEE_HONORIFICS)})\.?\s+", re.IGNORECASE
)


def manuscript_paths(root: Path) -> list[Path]:
    paths = [root / "main.tex"]
    paths.extend(sorted((root / "frontmatter").glob("*.tex")))
    paths.extend(sorted((root / "chapters").glob("*.tex")))
    return [path for path in paths if path.is_file()]


def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def abstract_word_count(text: str) -> int:
    match = ABSTRACT_PATTERN.search(text)
    if match is None:
        raise ValueError("no abstract environment found")
    prose = strip_comments(match.group(1))
    prose = NON_PROSE_COMMAND_PATTERN.sub("", prose)
    while FORMATTING_COMMAND_PATTERN.search(prose):
        prose = FORMATTING_COMMAND_PATTERN.sub(r"\1", prose)
    prose = re.sub(r"\\[A-Za-z@]+\*?", "", prose)
    prose = prose.replace("~", " ").replace("{", " ").replace("}", " ")
    return len(WORD_PATTERN.findall(prose))


def audit_sources(root: Path, *, strict: bool = False) -> list[str]:
    errors: list[str] = []
    paths = manuscript_paths(root)
    if not paths:
        return ["no manuscript sources found"]

    sources = {path: path.read_text(encoding="utf-8") for path in paths}
    combined = "\n".join(sources.values())
    main = sources.get(root / "main.tex", "")

    metadata_requirements = ("tagging=on", "pdfversion=2.0", "lang=en-US")
    compact_main = re.sub(r"\s+", "", main)
    for requirement in metadata_requirements:
        if requirement not in compact_main:
            errors.append(f"main.tex must set DocumentMetadata {requirement}")

    uncommented_main = strip_comments(main)
    for match in COMMITTEE_MEMBER_PATTERN.finditer(uncommented_main):
        member = match.group(1).strip()
        if COMMITTEE_HONORIFIC_PATTERN.match(member):
            line = uncommented_main.count("\n", 0, match.start()) + 1
            errors.append(
                f"main.tex:{line}: remove committee member honorific from {member!r}"
            )

    required_order = (
        r"\signaturepage",
        r"\maketitle",
        "frontmatter/acknowledgments.tex",
        "frontmatter/abstract.tex",
        r"\tableofcontents",
        r"\listoffigures",
        r"\listoftables",
        r"\mainmatter",
        "chapters/introduction.tex",
        "chapters/conclusion.tex",
        r"\begin{thesisbib}",
        "frontmatter/biographical-sketch.tex",
        "frontmatter/curriculum-vitae.tex",
    )
    positions = [main.find(item) for item in required_order]
    if any(position < 0 for position in positions):
        missing = [
            item for item, position in zip(required_order, positions) if position < 0
        ]
        errors.append("main.tex is missing required content: " + ", ".join(missing))
    elif positions != sorted(positions):
        errors.append("main.tex content is not in the required OGE order")

    try:
        word_count = abstract_word_count(combined)
    except ValueError as error:
        errors.append(str(error))
    else:
        if word_count > MAX_ABSTRACT_WORDS:
            errors.append(
                f"abstract contains {word_count} words; maximum is {MAX_ABSTRACT_WORDS}"
            )

    for path, original_text in sources.items():
        text = strip_comments(original_text)
        relative = path.relative_to(root)
        for match in RAW_GRAPHICS_PATTERN.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            errors.append(
                f"{relative}:{line}: use an accessible graphics wrapper instead of {match.group(0)}"
            )
        for match in RAW_TABLE_PATTERN.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            errors.append(
                f"{relative}:{line}: use AccessibleTable so captions and headers are explicit"
            )
        for match in TIKZ_PATTERN.finditer(text):
            options = match.group(1) or ""
            if not re.search(
                r"(?:^|,)\s*(?:alt\s*=|artifact(?:\s*=|\s*(?:,|$)))", options
            ):
                line = text.count("\n", 0, match.start()) + 1
                errors.append(
                    f"{relative}:{line}: top-level TikZ picture needs alt={{{{...}}}} or artifact"
                )

    if strict and "TEMPLATE-TODO" in combined:
        markers = sum(text.count("TEMPLATE-TODO") for text in sources.values())
        errors.append(
            f"resolve all TEMPLATE-TODO markers before submission ({markers} remain)"
        )

    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--strict", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors = audit_sources(args.root.resolve(), strict=args.strict)
    if errors:
        for error in errors:
            print(f"source-audit: FAIL: {error}", file=sys.stderr)
        return 1
    print("source-audit: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
