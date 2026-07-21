# Repository Guidelines

## Sources of truth

- Follow `STYLE.md` for writing, formatting, manuscript, accessibility, and
  final-review rules.
- Treat the current UT Dallas OGE guides as authoritative. Run
  `make check-oge-guidance` before submission and review any changed source,
  date, download, or hash before updating this repository.
- Keep `utdthesis.cls` byte-for-byte identical to the current official OGE
  archive. Put community additions in separate `.sty`, source, or script files.

## Document workflow

- Edit `main.tex`, `frontmatter/`, `chapters/`, and `references.bib`.
- Resolve every `TEMPLATE-TODO` marker before submission.
- Treat the abstract, introduction, and conclusion as standalone reader-facing
  sections. Re-expand non-universal acronyms in the abstract and at first use
  in the body.
- The introduction must explain the area’s importance, research question, and
  author contribution. The conclusion must restate the contribution and
  synthesize the evidence for the method’s effectiveness or theory’s validity.
- Use `$citation-verifier` for every new or changed academic citation. Assign
  one citation occurrence to each read-only citation verifier agent and
  consolidate parallel results in manuscript order.

## Accessibility and layout

- Use `\AccessibleImage`, `\DecorativeImage`, `\AccessibleSvg`, or
  `\DecorativeSvg`; do not use raw `\includegraphics` or `\includesvg` in
  manuscript sources.
- Give each informational top-level TikZ picture a concise `alt` key and mark
  decorative TikZ pictures as artifacts. A caption is not a substitute for a
  PDF alternate description.
- Use `AccessibleTable`, descriptive table captions, and explicit row and
  column headers. Keep table captions above tables and figure captions below
  figures. Do not wrap prose around floats or place independently numbered
  figures side by side.
- Verify `Tagged: yes`, structural tags, alternate descriptions, and table
  headers from the built PDF. Source keys alone are not proof.

## Manuscript chapters

- Publication repositories may be tracked as optional submodules under
  `chapters/papers/`; this is a recommendation, not a requirement.
- Prefer thin local adapters over copied or hand-edited generated chapters.
- Keep dissertation-only citations, credit text, and integration prose in the
  local adapter. Do not make a publication repository depend on bibliography
  keys that exist only in the dissertation.
- Before updating a publication submodule pointer, run that repository's own
  full-source quality gate, including appendix or supplemental builds when it
  provides them.
- Record authorship, contribution, publication status, permissions, credit
  lines, department, and mail stop as required by current OGE guidance.
- Keep one final bibliography unless the author deliberately adopts a
  consistently applied chapter-local scheme described in `STYLE.md`.

## Definition of done

- Run `make check` before handing off ordinary changes.
- Run `make overleaf-check` after changing packaging or compile inputs.
- Run `make submission-check` on completed submission candidates. Automated
  checks do not replace page-by-page review or OGE’s Passed Accessibility
  Report.
- Do not commit PDFs, ZIP archives, Inkscape intermediates, or build output.
