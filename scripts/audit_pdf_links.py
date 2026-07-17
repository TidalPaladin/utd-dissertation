#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pymupdf>=1.26,<2"]
# ///
"""Audit internal PDF destinations and aggregate-bibliography resolution."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

GROUP_PATTERN = re.compile(r"\\(?:citation|bibcite)\{([^{}]+)\}")
UNDEFINED_PATTERNS = (
    re.compile(r"LaTeX Warning: Reference .* undefined"),
    re.compile(r"Package natbib Warning: Citation .* undefined"),
    re.compile(r"There were undefined references"),
    re.compile(r"There were undefined citations"),
    re.compile(r"destination with the same identifier"),
)


def citation_sets(aux_text: str) -> tuple[set[str], set[str]]:
    citations: set[str] = set()
    bibliography: set[str] = set()
    for line in aux_text.splitlines():
        if line.startswith(r"\citation"):
            match = GROUP_PATTERN.search(line)
            if match:
                citations.update(key.strip() for key in match.group(1).split(","))
        elif line.startswith(r"\bibcite"):
            match = GROUP_PATTERN.search(line)
            if match:
                bibliography.add(match.group(1).strip())
    return citations, bibliography


def audit(
    pdf_path: Path, aux_text: str, log_text: str
) -> tuple[list[tuple[int, int, str, int, str]], list[str]]:
    import pymupdf

    rows: list[tuple[int, int, str, int, str]] = []
    errors: list[str] = []
    document = pymupdf.open(pdf_path)
    internal_links = 0
    for page_number in range(1, document.page_count + 1):
        page = document.load_page(page_number - 1)
        for link_index, link in enumerate(page.get_links(), start=1):
            if link.get("kind") not in {pymupdf.LINK_GOTO, pymupdf.LINK_NAMED}:
                continue
            internal_links += 1
            target = link.get("page", -1)
            rectangle = pymupdf.Rect(link["from"])
            clicked_text = " ".join(page.get_textbox(rectangle).split())
            status = "pass"
            if not isinstance(target, int) or not 0 <= target < document.page_count:
                status = "fail-invalid-destination"
                errors.append(
                    f"page {page_number} link {link_index} has invalid target {target!r}"
                )
            rows.append((page_number, link_index, clicked_text, target + 1, status))
    if internal_links == 0:
        errors.append("PDF contains no internal links")

    for heading in ("TABLE OF CONTENTS", "LIST OF FIGURES", "LIST OF TABLES"):
        pages = []
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            if heading in page.get_text():
                pages.append(page)
        if not pages:
            errors.append(f"PDF is missing {heading.title()}")
            continue
        if not any(
            link.get("kind") in {pymupdf.LINK_GOTO, pymupdf.LINK_NAMED}
            for page in pages
            for link in page.get_links()
        ):
            errors.append(f"{heading.title()} contains no internal links")
    document.close()

    citations, bibliography = citation_sets(aux_text)
    missing = sorted(citations - bibliography)
    if missing:
        errors.append("citations missing from aggregate bibliography: " + ", ".join(missing))

    for pattern in UNDEFINED_PATTERNS:
        match = pattern.search(log_text)
        if match:
            errors.append(f"build log contains: {match.group(0)}")

    return rows, errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--aux", required=True, type=Path)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows, errors = audit(
        args.pdf,
        args.aux.read_text(encoding="utf-8", errors="replace"),
        args.log.read_text(encoding="utf-8", errors="replace"),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(("source_page", "link_index", "text", "target_page", "status"))
        writer.writerows(rows)
    if errors:
        for error in errors:
            print(f"link-audit: FAIL: {error}", file=sys.stderr)
        return 1
    print(f"link-audit: PASS ({len(rows)} internal links; {args.report})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
