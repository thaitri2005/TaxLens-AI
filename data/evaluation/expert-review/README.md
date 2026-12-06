# Expert review packet

**Owned by Le Hung since 07/12/2026; status and next steps in [handover-hung.md](handover-hung.md).**

For the domain expert introduced by Prof. Thanh (24/11/2026). She is outside the claude.ai organization,
so the review goes to her as an Excel workbook by email (07/12/2026): `build_workbook.py` writes
`TaxLens-expert-review.xlsx` from `packet.json` (same items and choices as the page, without the judge's
grades), and `read_workbook.py` reads the filled file back into JSON. The claude.ai page (`index.html`)
stays for reviewers inside the organization.

- `collect.py` gathers the content from the corpus and saved runs (no model calls), into `packet-data.json`.
- `packet.json` is the filtered set the page shows: 25 documents flagged as "may have ended", 13 old
  documents with no recorded ending that outrank current law, the essential provisions of the 17 hard
  cases (with L4 and A7's open points), and the 16 graded answers (the judge's grade is shown only after
  the expert gives hers).
- Left out on purpose: the 178 documents the ministry lists as in force but our list ends, approving new
  gold cases, and document numbers that need the originals (see evaluation-status.md, "For people").
