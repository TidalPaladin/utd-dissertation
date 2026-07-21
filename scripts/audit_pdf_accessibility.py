#!/usr/bin/env python3
"""Verify accessibility properties in a built PDF with Poppler."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


STRUCTURE_LINE = re.compile(r"^(\s*)([A-Za-z][A-Za-z0-9]*)\b(.*)$")
CONTENTS_ENTRY_PATTERN = re.compile(r"\\contentsline\s*\{(?P<kind>figure|table)\}")


def run(command: list[str]) -> str:
    result = subprocess.run(
        command,
        check=False,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or "command failed: " + " ".join(command)
        )
    return result.stdout


def parse_pdfinfo(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values


def structure_nodes(text: str) -> list[tuple[int, str, str]]:
    nodes: list[tuple[int, str, str]] = []
    for line in text.splitlines():
        match = STRUCTURE_LINE.match(line)
        if match:
            nodes.append((len(match.group(1)), match.group(2), match.group(3).strip()))
    return nodes


def count_contents_entries(text: str, kind: str) -> int:
    return sum(
        match.group("kind") == kind for match in CONTENTS_ENTRY_PATTERN.finditer(text)
    )


def expected_structure_counts(pdf_path: Path) -> tuple[int, int]:
    counts: list[int] = []
    aux_path = pdf_path.with_suffix(".aux")
    for suffix, kind in ((".lof", "figure"), (".lot", "table")):
        index_path = pdf_path.with_suffix(suffix)
        if index_path.exists():
            index_text = index_path.read_text(encoding="utf-8", errors="replace")
        elif aux_path.exists():
            index_text = aux_path.read_text(encoding="utf-8", errors="replace")
        else:
            raise RuntimeError(f"missing build indexes {index_path} and {aux_path}")
        counts.append(count_contents_entries(index_text, kind))
    return counts[0], counts[1]


def audit_outputs(
    info_text: str,
    structure_text: str,
    *,
    expected_figures: int = 0,
    expected_tables: int = 0,
) -> list[str]:
    errors: list[str] = []
    info = parse_pdfinfo(info_text)
    expected = {
        "Tagged": "yes",
        "Suspects": "no",
        "PDF version": "2.0",
    }
    for key, value in expected.items():
        if info.get(key, "").lower() != value:
            errors.append(
                f"{key} must be {value!r}, found {info.get(key, 'missing')!r}"
            )
    if "612 x 792 pts (letter)" not in info.get("Page size", ""):
        errors.append(
            f"Page size must be U.S. letter, found {info.get('Page size', 'missing')!r}"
        )
    if not info.get("Title"):
        errors.append("PDF Title metadata is missing")

    nodes = structure_nodes(structure_text)
    tags = [tag for _, tag, _ in nodes]
    if not any(tag.startswith("H") and tag[1:].isdigit() for tag in tags):
        errors.append("no tagged heading was found")

    figures = [
        (details, index)
        for index, (_, tag, details) in enumerate(nodes)
        if tag == "Figure"
    ]
    if len(figures) < expected_figures:
        errors.append(
            f"expected at least {expected_figures} Figure structure elements, "
            f"found {len(figures)}"
        )
    for details, index in figures:
        if not re.search(r'\[".+"\]', details):
            errors.append(
                f"Figure structure element {index + 1} has no alternate description"
            )

    table_indexes = [index for index, (_, tag, _) in enumerate(nodes) if tag == "Table"]
    if len(table_indexes) < expected_tables:
        errors.append(
            f"expected at least {expected_tables} Table structure elements, "
            f"found {len(table_indexes)}"
        )
    for table_index in table_indexes:
        indent = nodes[table_index][0]
        descendants: list[str] = []
        for node_indent, tag, _ in nodes[table_index + 1 :]:
            if node_indent <= indent:
                break
            descendants.append(tag)
        for required in ("TR", "TH", "TD"):
            if required not in descendants:
                errors.append(f"Table structure element lacks {required} descendants")

    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        info_text = run(["pdfinfo", str(args.pdf)])
        structure_text = run(["pdfinfo", "-struct", str(args.pdf)])
        expected_figures, expected_tables = expected_structure_counts(args.pdf)
    except RuntimeError as error:
        print(f"accessibility-audit: FAIL: {error}", file=sys.stderr)
        return 1

    errors = audit_outputs(
        info_text,
        structure_text,
        expected_figures=expected_figures,
        expected_tables=expected_tables,
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        info_text.rstrip(),
        "",
        "EXPECTED STRUCTURE COUNTS",
        f"Figures: {expected_figures}",
        f"Tables: {expected_tables}",
        "",
        "STRUCTURE",
        structure_text.rstrip(),
    ]
    if errors:
        report_lines.extend(["", "FAILURES", *errors])
    args.report.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    if errors:
        for error in errors:
            print(f"accessibility-audit: FAIL: {error}", file=sys.stderr)
        return 1
    print(f"accessibility-audit: PASS ({args.report})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
