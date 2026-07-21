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
from dataclasses import dataclass
from pathlib import Path

GROUP_PATTERN = re.compile(r"\\(?:citation|bibcite)\{([^{}]+)\}")
UNDEFINED_PATTERNS = (
    re.compile(r"LaTeX Warning: Reference .* undefined"),
    re.compile(r"Package natbib Warning: Citation .* undefined"),
    re.compile(r"There were undefined references"),
    re.compile(r"There were undefined citations"),
    re.compile(r"destination with the same identifier"),
)
CONTENTS_HEADINGS = {
    ".toc": "TABLE OF CONTENTS",
    ".lof": "LIST OF FIGURES",
    ".lot": "LIST OF TABLES",
}
TOC_LEVELS = {
    "part": -1,
    "chapter": 0,
    "section": 1,
    "subsection": 2,
    "subsubsection": 3,
    "paragraph": 4,
    "subparagraph": 5,
}
DEFAULT_TOC_DEPTH = 2


@dataclass(frozen=True)
class ContentsEntry:
    title: str
    destination: str
    kind: str = "section"


@dataclass(frozen=True)
class ContentsLink:
    source_page: int
    destination: str
    target_page: int


def parse_one_latex_group(text: str, start: int) -> tuple[str, int]:
    if start >= len(text) or text[start] != "{":
        raise ValueError("expected LaTeX group")
    depth = 0
    chars: list[str] = []
    index = start
    while index < len(text):
        char = text[index]
        if char == "{":
            depth += 1
            if depth > 1:
                chars.append(char)
        elif char == "}":
            depth -= 1
            if depth == 0:
                return "".join(chars), index + 1
            chars.append(char)
        else:
            chars.append(char)
        index += 1
    raise ValueError("unterminated LaTeX group")


def parse_latex_groups(text: str) -> list[str]:
    groups: list[str] = []
    index = 0
    while index < len(text):
        while index < len(text) and text[index].isspace():
            index += 1
        if index >= len(text) or text[index] != "{":
            break
        value, index = parse_one_latex_group(text, index)
        groups.append(value)
    return groups


def strip_latex_commands(text: str) -> str:
    text = re.sub(r"\\numberline\s*\{[^{}]*\}", "", text)
    text = re.sub(
        r"\\(?:MakeTextUppercase|ignorespaces)\s*(?:\[[^\]]*\])?\{([^{}]*)\}",
        r"\1",
        text,
    )
    text = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", text)
    text = text.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", text).strip()


def parse_contents_entries(text: str) -> tuple[ContentsEntry, ...]:
    entries: list[ContentsEntry] = []
    for line in text.splitlines():
        command_start = line.find(r"\contentsline")
        if command_start < 0:
            continue
        groups = parse_latex_groups(line[command_start + len(r"\contentsline") :])
        if len(groups) < 4:
            continue
        kind, title, _page, destination = groups[:4]
        entries.append(ContentsEntry(strip_latex_commands(title), destination, kind))
    return tuple(entries)


def rendered_contents_entries(
    suffix: str, entries: tuple[ContentsEntry, ...]
) -> tuple[ContentsEntry, ...]:
    """Return entries rendered by the class's default contents depth."""
    if suffix != ".toc":
        return entries
    return tuple(
        entry
        for entry in entries
        if TOC_LEVELS.get(entry.kind, DEFAULT_TOC_DEPTH + 1) <= DEFAULT_TOC_DEPTH
    )


def contents_link_errors(
    expected: dict[str, tuple[ContentsEntry, ...]],
    page_ranges: dict[str, tuple[int, int]],
    links: tuple[ContentsLink, ...],
    destination_pages: dict[str, int],
) -> list[str]:
    errors: list[str] = []
    for suffix, entries in expected.items():
        start_page, end_page = page_ranges[suffix]
        range_links = [
            link for link in links if start_page <= link.source_page <= end_page
        ]
        for entry in entries:
            matching = [
                link for link in range_links if link.destination == entry.destination
            ]
            if not matching:
                errors.append(
                    f"{CONTENTS_HEADINGS[suffix]} entry {entry.title!r} is not linked"
                )
                continue
            expected_page = destination_pages.get(entry.destination)
            if expected_page is None or matching[0].target_page != expected_page:
                errors.append(
                    f"{CONTENTS_HEADINGS[suffix]} entry {entry.title!r} has target page "
                    f"{matching[0].target_page}, expected {expected_page!r}"
                )
    return errors


def first_page_line(page: object) -> str:
    text = page.get_text()  # type: ignore[attr-defined]
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def contents_page_ranges(
    document: object, expected: dict[str, tuple[ContentsEntry, ...]]
) -> dict[str, tuple[int, int]]:
    first_lines = [
        first_page_line(document[index]) for index in range(document.page_count)
    ]  # type: ignore[attr-defined]
    starts: dict[str, int] = {}
    for suffix, heading in CONTENTS_HEADINGS.items():
        if suffix not in expected:
            continue
        try:
            starts[suffix] = first_lines.index(heading) + 1
        except ValueError as error:
            raise ValueError(f"PDF is missing {heading.title()}") from error

    ordered = [suffix for suffix in CONTENTS_HEADINGS if suffix in starts]
    ranges: dict[str, tuple[int, int]] = {}
    for index, suffix in enumerate(ordered):
        start = starts[suffix]
        if index + 1 < len(ordered):
            end = starts[ordered[index + 1]] - 1
        else:
            body_start = next(
                (
                    page_number
                    for page_number, line in enumerate(first_lines, start=1)
                    if page_number > start and re.fullmatch(r"CHAPTER\s+1", line)
                ),
                None,
            )
            if body_start is None:
                raise ValueError(
                    "PDF is missing the first body chapter after contents lists"
                )
            end = body_start - 1
        ranges[suffix] = (start, end)
    return ranges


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
    pdf_path: Path,
    aux_text: str,
    log_text: str,
    contents_texts: dict[str, str] | None = None,
) -> tuple[list[tuple[int, int, str, int, str]], list[str]]:
    import pymupdf

    rows: list[tuple[int, int, str, int, str]] = []
    errors: list[str] = []
    document = pymupdf.open(pdf_path)
    internal_links = 0
    contents_links: list[ContentsLink] = []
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
            named_destination = str(link.get("nameddest", ""))
            if named_destination and isinstance(target, int):
                contents_links.append(
                    ContentsLink(page_number, named_destination, target + 1)
                )
    if internal_links == 0:
        errors.append("PDF contains no internal links")

    if contents_texts is not None:
        expected = {
            suffix: rendered_contents_entries(suffix, parse_contents_entries(text))
            for suffix, text in contents_texts.items()
        }
        try:
            page_ranges = contents_page_ranges(document, expected)
        except ValueError as error:
            errors.append(str(error))
        else:
            names = document.resolve_names()
            destination_pages = {
                name: int(details["page"]) + 1
                for name, details in names.items()
                if isinstance(details.get("page"), int)
            }
            errors.extend(
                contents_link_errors(
                    expected,
                    page_ranges,
                    tuple(contents_links),
                    destination_pages,
                )
            )
    document.close()

    citations, bibliography = citation_sets(aux_text)
    missing = sorted(citations - bibliography)
    if missing:
        errors.append(
            "citations missing from aggregate bibliography: " + ", ".join(missing)
        )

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
    contents_texts: dict[str, str] = {}
    for suffix in CONTENTS_HEADINGS:
        path = args.aux.with_suffix(suffix)
        if not path.exists():
            print(f"link-audit: FAIL: missing build index {path}", file=sys.stderr)
            return 1
        contents_texts[suffix] = path.read_text(encoding="utf-8", errors="replace")
    rows, errors = audit(
        args.pdf,
        args.aux.read_text(encoding="utf-8", errors="replace"),
        args.log.read_text(encoding="utf-8", errors="replace"),
        contents_texts,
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
