# OGE Source Baseline

This file records the official UT Dallas Office of Graduate Education sources
used to build this community template. Last checked: **2026-07-17**.

Do not assume these dates or hashes remain current. Run
`make check-oge-guidance`, open each changed source, and update the template only
after reviewing the new official guidance. The official sources override this
repository.

## Web guidance

| Source | URL | Baseline observation |
| --- | --- | --- |
| Dissertation and Thesis | <https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/> | Page states “Revised June 2026”; LaTeX template listed as updated 1/25/2024. |
| Formatting Guide | <https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/formatting-guide/> | Defines content, order, margins, accessibility, figures, tables, references, and manuscript format. |
| Submission Guide | <https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/submission-guide/> | Defines the current submission and publication process. |
| Doctoral Dissertation Checklist | <https://graduate.utdallas.edu/new-and-current-students/dissertation-and-thesis/doctoral-dissertation-checklist/> | Defines the doctoral preparation and submission checklist. |

## Official downloads

| Artifact | Official source | SHA-256 on 2026-07-17 |
| --- | --- | --- |
| LaTeX template ZIP | <https://utdallas.app.box.com/s/3fogcnrbywkb3ap7wmg4db0mrj2qifu4> | `8439ece9ae27378b767ad2e51a397d9ed2113c72cc25d838d009bc3e1116cc53` |
| `utdthesis.cls` inside the ZIP | Same archive | `f401ed31ba45e71b14225924f53378908fa2ba41dd68608617058c85da0407d3` |
| Accessibility Requirements PDF | <https://utdallas.app.box.com/s/ejf1vpt4aiiw6qs1qz4hd5rou49rbyc7> | `c00512fc46a743d32e65f13e575f43579b984d0c26780d7ea5208885749c74e1` |
| Sample Pages PDF | <https://utdallas.app.box.com/s/td6jmvqkry19dnrmoexmozkj08yvp4vt> | `fa76b905f001907e15e8753cee7831e318c5c137501cba22f6fcc6fe51575caf` |

The accessibility handout and sample pages both display “Date updated:
06/04/26.” The downloaded class identifies itself as `utdthesis` version 1.11,
dated 2023-11-09.

## Provenance boundary

`utdthesis.cls` is copied byte-for-byte from the official OGE LaTeX archive.
It contains no explicit license notice. The repository’s Apache-2.0 license
applies to the community-maintained files and does not assert ownership of or
relicense the official class. See `NOTICE`.
