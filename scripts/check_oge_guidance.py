#!/usr/bin/env python3
"""Compare current official OGE resources with the reviewed baseline."""

from __future__ import annotations

import hashlib
import io
import subprocess
import sys
import urllib.request
import zipfile


PAGES = {
    "landing": (
        "https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/",
        ("Revised June 2026", "updated 1/25/2024", "Accessibility Requirements"),
    ),
    "formatting guide": (
        "https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/formatting-guide/",
        (
            "Dissertation and Thesis Formatting Guide",
            "Use of Previously Published Paper(s) Within a Dissertation/Thesis",
            "Accessibility Requirements",
        ),
    ),
    "submission guide": (
        "https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/submission-guide/",
        ("Dissertation and Thesis Submission Guide",),
    ),
    "doctoral checklist": (
        "https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/doctoral-dissertation-checklist/",
        ("Doctoral Dissertation Checklist",),
    ),
}
DOWNLOADS = {
    "LaTeX template ZIP": (
        "https://utdallas.app.box.com/shared/static/3fogcnrbywkb3ap7wmg4db0mrj2qifu4.zip",
        "8439ece9ae27378b767ad2e51a397d9ed2113c72cc25d838d009bc3e1116cc53",
        (),
    ),
    "accessibility handout": (
        "https://utdallas.app.box.com/shared/static/ejf1vpt4aiiw6qs1qz4hd5rou49rbyc7.pdf",
        "c00512fc46a743d32e65f13e575f43579b984d0c26780d7ea5208885749c74e1",
        ("Date updated:", "06/04/26"),
    ),
    "sample pages": (
        "https://utdallas.app.box.com/shared/static/td6jmvqkry19dnrmoexmozkj08yvp4vt.pdf",
        "fa76b905f001907e15e8753cee7831e318c5c137501cba22f6fcc6fe51575caf",
        ("Date updated:", "06/04/26"),
    ),
}
CLASS_HASH = "f401ed31ba45e71b14225924f53378908fa2ba41dd68608617058c85da0407d3"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "utd-dissertation-guidance-check/1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def missing_markers(text: str, markers: tuple[str, ...]) -> list[str]:
    return [marker for marker in markers if marker.casefold() not in text.casefold()]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract_pdf_text(data: bytes) -> str:
    result = subprocess.run(
        ["pdftotext", "-", "-"],
        input=data,
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or "pdftotext failed")
    return result.stdout.decode("utf-8", errors="replace")


def check_pages(fetcher=fetch) -> tuple[list[str], list[str]]:
    messages: list[str] = []
    errors: list[str] = []
    for name, (url, markers) in PAGES.items():
        try:
            text = fetcher(url).decode("utf-8", errors="replace")
        except Exception as error:  # Network errors need concise handoff context.
            errors.append(f"could not fetch {name}: {error}")
            continue
        missing = missing_markers(text, markers)
        if missing:
            errors.append(f"{name} changed; missing markers: {', '.join(missing)}")
        else:
            messages.append(f"oge-guidance: {name}: current baseline markers found")
    return messages, errors


def main() -> int:
    page_messages, errors = check_pages()
    for message in page_messages:
        print(message)

    downloaded: dict[str, bytes] = {}
    for name, (url, expected_hash, revision_markers) in DOWNLOADS.items():
        try:
            data = fetch(url)
        except Exception as error:
            errors.append(f"could not fetch {name}: {error}")
            continue
        downloaded[name] = data
        actual_hash = sha256(data)
        if actual_hash != expected_hash:
            errors.append(f"{name} changed: expected {expected_hash}, found {actual_hash}")
        else:
            print(f"oge-guidance: {name}: SHA-256 matches")
        if revision_markers:
            try:
                text = extract_pdf_text(data)
            except (OSError, RuntimeError) as error:
                errors.append(f"could not inspect {name} revision marker: {error}")
                continue
            missing = missing_markers(text, revision_markers)
            if missing:
                errors.append(
                    f"{name} revision marker changed; missing: {', '.join(missing)}"
                )
            else:
                print(f"oge-guidance: {name}: revision marker matches")

    archive = downloaded.get("LaTeX template ZIP")
    if archive is not None:
        try:
            with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
                class_names = [name for name in bundle.namelist() if name.endswith("utdthesis.cls")]
                if len(class_names) != 1:
                    errors.append(f"official archive contains {len(class_names)} utdthesis.cls files")
                else:
                    actual_hash = sha256(bundle.read(class_names[0]))
                    if actual_hash != CLASS_HASH:
                        errors.append(
                            f"official utdthesis.cls changed: expected {CLASS_HASH}, found {actual_hash}"
                        )
                    else:
                        print("oge-guidance: official utdthesis.cls: SHA-256 matches")
        except zipfile.BadZipFile:
            errors.append("official LaTeX download is not a valid ZIP archive")

    if errors:
        for error in errors:
            print(f"oge-guidance: FAIL: {error}", file=sys.stderr)
        print(
            "oge-guidance: review the current official sources before updating dates or hashes",
            file=sys.stderr,
        )
        return 1
    print("oge-guidance: PASS (baseline last reviewed 2026-07-17)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
