# UT Dallas Dissertation Template

This repository is a community-maintained LaTeX starting point for doctoral
dissertations at The University of Texas at Dallas. It combines the official
`utdthesis.cls` with tagged-PDF support, accessibility checks, source audits,
and an Overleaf export. It is not an Office of Graduate Education (OGE)
publication or a guarantee of approval.

The current OGE guides always take precedence. Review the [OGE dissertation
and thesis page](https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/),
[formatting guide](https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/formatting-guide/),
[submission guide](https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/submission-guide/),
and [doctoral checklist](https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/doctoral-dissertation-checklist/)
at the start of the semester and again before submission. See
[`OGE-SOURCES.md`](OGE-SOURCES.md) for the exact sources and versions used by
this repository.

## Quick start

Install TeX Live 2025 or newer with `latexmk`, BibTeX, ChkTeX, TikZ, the `svg`
package, and current LaTeX PDF-tagging support. The checks also require Poppler
(`pdfinfo` and `pdftotext`), Inkscape, `uv`, `zip`, and `unzip`.

```sh
make init-submodules
make
make check
```

The PDF is written to `build/dissertation.pdf`. Replace every
`TEMPLATE-TODO` item, then use the stricter handoff gate:

```sh
make submission-check
```

The starter intentionally fails `make submission-check` until all template
markers have been resolved. A passing automated check is not OGE approval and
does not replace the final Adobe Acrobat Pro accessibility check.

## Repository layout

- `main.tex` owns document metadata, packages, required page order, and chapter
  inclusion.
- `frontmatter/` contains acknowledgments, abstract, biographical sketch, and
  curriculum vitae sources.
- `chapters/` contains the dissertation body.
- `dissertation-accessibility.sty` provides accessible graphics and table
  interfaces.
- `utdthesis.cls` is an unmodified copy from the official OGE LaTeX archive.
- `STYLE.md` records writing, formatting, manuscript, and accessibility rules.
- `scripts/` and `tests/` implement the verification pipeline.

Do not edit `utdthesis.cls` locally. If OGE publishes a replacement, run
`make check-oge-guidance`, inspect the upstream archive, replace the class
verbatim, update its recorded hash, and rebuild the complete document.

## Attribution and licensing

Dr. Kevin W. Hamlen originally created `utdthesis` in December 2012. The
current official archive's sample source records that authorship, and the
[historical public template](https://www.overleaf.com/latex/templates/university-of-texas-at-dallas-dissertations-and-theses-template/vqpsvjkrqrgx)
preserves the same statement.

The Apache License 2.0 applies to the community-maintained files in this
repository, not to `utdthesis.cls`. The official archive instructs dissertation
authors to place the class in their projects but provides no explicit license
for modifying, relicensing, or sublicensing it. This repository therefore keeps
the class byte-for-byte identical to the official copy and claims no broader
rights. See [`NOTICE`](NOTICE) and [`OGE-SOURCES.md`](OGE-SOURCES.md) for the
full attribution, source record, and licensing findings.

## Build and verification targets

<!-- markdownlint-disable MD013 -->

| Target | Purpose |
| --- | --- |
| `make` | Build the tagged dissertation PDF. |
| `make lint` | Run ChkTeX and manuscript source checks. |
| `make test` | Run unit tests and tagged SVG, TikZ, and table regressions. |
| `make audit-accessibility` | Inspect PDF metadata and structure, cross-checking Figure and Table tags against the rendered list indexes. |
| `make audit-links` | Check every rendered contents-list destination, internal links, citations, labels, and build warnings. |
| `make check` | Run the complete offline handoff gate. |
| `make submission-check` | Clean-build, run all checks, reject placeholders, and compare current OGE sources. |
| `make check-oge-guidance` | Fetch current OGE resources and compare the recorded revision markers and hashes. |
| `make overleaf-zip` | Export locally reachable compile inputs to `build/dissertation-overleaf.zip`. |
| `make overleaf-check` | Extract and rebuild the Overleaf archive in isolation. |
| `make clean` | Remove generated LaTeX and audit artifacts. |

<!-- markdownlint-enable MD013 -->

`make check` is network-free. `make check-oge-guidance` and
`make submission-check` require network access to current OGE pages and Box
downloads.

## Accessible figures and tables

Use the repository interfaces instead of raw graphics commands in manuscript
sources:

```tex
\AccessibleImage[width=.8\textwidth]{Concise description of the visual result.}{figures/result.pdf}
\DecorativeImage[width=.2\textwidth]{figures/ornament.pdf}
\AccessibleSvg[width=.8\textwidth]{Concise description of the diagram.}{figures/process.svg}

\begin{tikzpicture}[alt={Concise description of the diagram.}]
  % TikZ content
\end{tikzpicture}

\begin{AccessibleTable}{Descriptive caption.}{tab:example}{1}{1}
  \begin{tabular}{ll}
    \toprule
    Column one & Column two \\
    \midrule
    Value & Value \\
    \bottomrule
  \end{tabular}
\end{AccessibleTable}
```

The last two `AccessibleTable` arguments explicitly identify the header rows
and header columns. Use an empty final argument only when the table genuinely
has no row-header column.

Captions remain necessary, but they are not proof that a PDF `Figure` has an
alternate description. `make audit-accessibility` checks the built PDF rather
than trusting source-level keys and compares its Figure and Table structure
counts with the generated list indexes.

## Manuscript-format dissertations

A manuscript-format dissertation can track each publication chapter as an
optional Git submodule:

```sh
git submodule add -b main https://github.com/example/paper.git chapters/papers/paper-slug
make init-submodules
```

Keep a thin adapter in `chapters/` that inputs the publication’s
chapter-compatible source. Do not copy publication output into a generated
tree unless the project genuinely requires a reproducible transformation. Put
dissertation-only citations, publication-status text, and other integration
prose in the adapter rather than the publication repository. A publication
source must resolve citations from its own bibliography and remain
independently buildable. Before updating its submodule pointer, run the
publication repository's full-source quality gate, including appendix or
supplemental builds when available.
Record authorship, individual contributions, publication status or citation,
permissions, and required credit lines. When applicable, add a separate
published-chapter title page with the generic affiliation `Department of
<department>, <mail stop>` and omit the words `Mail Stop` unless current UTD
guidance requests them. The template uses one final bibliography by default.
See `STYLE.md` before choosing chapter-local reference lists.

## Citation verification with Codex

The repository includes `$citation-verifier` and a read-only citation verifier
agent. Assign one citation occurrence to each worker, preserve manuscript
order, and run no more than eight workers at once. Each result reports
`VERIFIED`, `PARTIAL`, `INACCURATE`, or `UNVERIFIABLE`; the parent agent then
consolidates the reports in source order.

Additional reusable Codex workflows are available in
[TidalPaladin/skills](https://github.com/TidalPaladin/skills).

## Final manual review

Before submission:

1. Compare the PDF page by page with current OGE guidance and sample pages.
2. Inspect margins, page order, numbering, captions, float placement, links,
   reference breaks, spelling, and publication credit.
3. Open the final PDF in Adobe Acrobat Pro and select **All tools > Prepare for
   accessibility**. The template is already tagged, so do not run
   **Automatically tag PDF** unless the final file has lost its tags.
4. Use **Add alternate text** to review every figure, table, and image. Then
   select **Check for accessibility**, match the settings shown in the current
   OGE handout, and start the check.
5. Repair every item marked **Failed**, including document-title failures, and
   rerun the check. Save the remediated PDF and supply the Passed Accessibility
   Report required by OGE.
6. Confirm the submitted PDF is the defended, final version. OGE states that
   changes cannot be made after approval.
