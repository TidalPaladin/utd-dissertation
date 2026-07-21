# Dissertation Style and Submission Guide

This guide translates current UT Dallas OGE requirements and recurring review
problems into authoring rules. It does not replace the current OGE guides, an
approved disciplinary style manual, advisor or committee direction, or an OGE
format review.

## Authority and currency

1. Follow the current OGE formatting guide, submission guide, checklist,
   accessibility handout, sample pages, and official template.
2. Follow program and committee requirements where they add to OGE guidance.
3. Apply one recognized disciplinary style manual consistently.
4. Treat this repository as an implementation aid. When it conflicts with a
   current official source, the official source wins.

Run `make check-oge-guidance` at the start of the writing period, at the start
of the graduation semester, and before final submission. Read the changed
official material rather than updating hashes without review.

## Required organization

Use the official preliminary-page and body order represented in `main.tex`:
first page, optional copyright and dedication pages, title page, required
acknowledgments, abstract, linked table of contents, linked lists of figures and
tables, body chapters, appendices when present, references, biographical
sketch, and curriculum vitae. The first printed preliminary-page number appears
on the acknowledgments. Body numbering restarts at Arabic page 1. The
curriculum vitae need not continue main-text pagination.

Link every entry in the table of contents, list of figures, and list of tables.
Give committee members and the abstract supervisor without honorifics on the
first page and in metadata fields. Narrative prose may retain appropriate
titles.

Do not submit empty major sections or instructional placeholders. OGE currently
allows the dedication, acknowledgments, biographical sketch, and curriculum
vitae to be added later, but the defended submission should otherwise be
complete.

## Reader-facing prose

Treat the abstract, introduction, and conclusion as sections that a reader may
encounter independently.

- Expand non-universal acronyms at first use in the abstract and again at first
  use in the body. Prefer plain words when an acronym is used only once.
- Keep the abstract within 500 words. State the research problem, importance,
  contribution, method or theory, principal evidence, and conclusion without
  relying on citations or later chapters.
- In the introduction, explain why the area matters, define the research
  question, distinguish the author’s contribution, state the evaluation or
  proof criteria, and preview the dissertation’s argument.
- In the conclusion, restate the question and contribution, then synthesize how
  the evidence demonstrates the method’s effectiveness or establishes the
  theory’s validity. Distinguish supported conclusions from limitations and
  future work.
- Use Standard English and perform a final spelling, grammar, punctuation, and
  terminology pass over prose, captions, headings, and front matter.

## Page and text formatting

- Use U.S. letter pages. The official class sets 1.25-inch top, left, and bottom
  margins and a 0.75-inch right margin, with centered page numbers 0.75 inch
  from the bottom. Do not load packages that change these values.
- Use the class’s 12-point default and consistent font and heading styles.
- Use double or one-and-a-half spacing consistently. Acknowledgments, abstract,
  and biographical sketch remain double-spaced. Bibliography entries are
  single-spaced internally with space between entries.
- Avoid widows, orphans, headings stranded at page bottoms, and large blank
  areas caused by floats. Continue prose before a deferred float when possible.
- Inspect every page digitally. Do not measure a printout because print and
  viewer scaling can change apparent dimensions.

## Figures and tables

- Introduce and explain each figure or table before it appears. Place it near
  its first substantive reference.
- Use “Figure” in prose, not an inconsistent abbreviation.
- Put table captions above tables and figure captions below figures. Captions
  must be descriptive and use consistent sentence style.
- Do not wrap body text around figures or tables. Do not combine independently
  numbered figures side by side. If panels form one figure, give the complete
  figure one number, one caption, and one alternate description.
- Do not leave a group of otherwise unreferenced figures or tables at the end
  of a chapter.
- If a dissertation uses chapter-local references, flush all chapter figures
  and tables before that chapter's `References` section and place no chapter
  material after the section.
- Typeset structured information as a real table with a clear caption and
  explicit header cells, not as a screenshot or a visually aligned list.
- Keep every float, caption, and rotated page inside the official margins.

Every informational graphic needs concise alternate text that communicates its
purpose or key content, usually in one or two sentences. Mark a purely
decorative graphic as an artifact. A caption serves sighted readers and the
list of figures; it does not prove that a PDF `Figure` has an alternate
description. Tables need a descriptive caption, meaningful headers, and tagged
header and data cells.

## References and links

- Cite only sources actually used, verify each claim against the cited work,
  and keep author, title, venue, year, pages, DOI, and other identifiers
  accurate.
- Use one citation and bibliography style consistently. The starter uses one
  final reference list.
- Keep each bibliography entry together when possible. Do not begin a new
  entry with only one or two lines remaining on a page.
- Use `\label`, `\ref`, and citation commands rather than manually typed
  numbers. Confirm that linked contents, lists, cross-references, and citations
  land on the intended destination in the final PDF.
- `make audit-links` verifies that every table-of-contents, list-of-figures, and
  list-of-tables destination rendered at the template's default contents depth
  is linked from the correct list pages.

## Manuscript-format dissertations

Confirm that the program and supervising professor permit manuscript format.
The introduction and conclusion must still connect the publication chapters
into a cohesive standalone work.

Tracking one publication repository per body chapter as a Git submodule often
works well because it preserves provenance and separates publication history
from dissertation integration. This pattern is optional. Prefer a small local
adapter that inputs a chapter-compatible source over copying or editing
generated output. Keep dissertation-only citations, publication-status text,
credit lines, and other integration prose in that adapter. Do not add a
citation to a publication source unless the key resolves from that
publication's own bibliography. Before updating a publication submodule
pointer, run the publication repository's complete quality gate, including
appendix or supplemental builds when available.

For each publication-derived chapter:

- Identify all authors and state the dissertation author’s contribution.
- State whether the work is published, accepted, submitted, or in preparation.
- Credit prior publication on the chapter’s first page using the publisher’s
  required wording.
- Obtain permission when reuse exceeds fair use and retain the permission
  record outside the public repository.
- Include the affiliation in the generic form `Department of <department>,
  <mail stop>` on a separate publication title page when current OGE
  sample-page guidance calls for it. Omit the words `Mail Stop` unless current
  UTD guidance requests them.
- Put related appendices before that chapter’s references when using local
  references.
- Put every figure and table before that chapter's references, and do not place
  substantive chapter material after the reference list.

OGE permits either a global reference list or consistent chapter-local lists.
If chapter-local lists are selected, every chapter, including the introduction
and conclusion, must use the same scheme. Do not mix local references with a
duplicate aggregate bibliography.

## Final submission review

Before uploading the final PDF:

1. Run `make submission-check` and resolve every reported item.
2. Compare the PDF with current OGE guidance and sample pages, including page
   order, title data, committee order, degree-conferral date, captions, margins,
   numbering, CV, and publication title pages.
3. Confirm permissions and credit lines for every reused figure, table,
   manuscript, questionnaire, and other copyrighted item.
4. Review the Turnitin result through the current UTD process.
5. In Adobe Acrobat Pro, open **All tools > Prepare for accessibility**. Retain
   the existing tags, review alternate text, run **Check for accessibility**
   with the current OGE handout settings, and repair every failed item.
6. Rerun the check, save the remediated PDF, and obtain the Passed Accessibility
   Report required by OGE.
7. Upload the complete defended document without PDF compression and confirm
   it is the version intended for permanent publication.
