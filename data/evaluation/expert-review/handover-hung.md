# Expert review: handed to Le Hung (07/12/2026)

**Owner: Le Hung.** He decides what goes to An, how it is worded and when, sends it himself, and is her
contact. Everything below was prepared by Tri and is a suggestion only: keep, change or drop any of it.

## Status

- Not sent. The claude.ai review page cannot be shared outside the organization, so the review goes as
  the Excel file `TaxLens-expert-review.xlsx` (built by `build_workbook.py` from `packet.json`).
- Prof. Thanh is waiting for An's feedback (his email of early December), so sooner is better.

## What the file asks (about 2 hours 15 minutes in all, any part on its own)

1. **Endings** (25 documents, about 25 minutes): did each stop applying by the date our guidance or
   amendment rule infers?
2. **Old documents** (13, about 15 minutes): were they in force on the case dates?
3. **Essential provisions** (17 hardest cases, about 50 minutes): are these the provisions that decide
   the answer? Carries two open questions: L4 (should the opening sentence of Decree 181/2025 Art 26 be
   the essential provision, not 26(2)-(3)?) and A7 (which provision, if any, supports "may choose the
   refund policy"?).
4. **Graded answers** (15, about 45 minutes): her own grade. The judge model's grades are left out.

## Worth checking before it goes

- Each item is a fair question from a practitioner's point of view, and the whole is a reasonable first
  request of her time.
- Sheet 3's legal text comes from the corpus: scanned documents carry OCR errors, and some provisions
  show the whole article (Decree 181/2025 Art 4, for example).
- The file was built and read back by script but not yet opened in Excel by a person.

## Suggested points for the covering email

Tri drafted one (kept outside the repo, since the repo is public; ask him for it). Its points: what
TaxLens is and how it is measured (34 gold cases; essential provisions in the top 5 at 0.31, top 20 at
0.53; 8 of 15 answers correct, 2 wrong, 5 refused); why an expert is needed (old law with no recorded
ending, an unvalidated ending rule, possibly wrong gold provisions, an AI judge of unknown reliability);
the four parts with times; that "Not sure" is fine and notes help most where she disagrees; to send the
file back, even part done; what happens with her answers (endings go live, gold set corrected, her grades
replace the judge's); credit as Prof. Thanh advises; an offer of a site account; cc Prof. Thanh, Hung,
Khai.

## If items change

Edit `packet.json` and rerun `python data/evaluation/expert-review/build_workbook.py`, so the file and
the records stay in step.

## When she replies

`python data/evaluation/expert-review/read_workbook.py <her file> --output <answers.json>` gives one
entry per answered row (section, item id, answer, note). Then, by section:

- **Endings / old documents:** confirmed endings go into the endings list
  (`data/evaluation/repeals/`), reloaded on Azure; rerun the baselines.
- **Essential provisions:** corrections go into `data/evaluation/gold_set_v1.csv` by the
  [annotation guideline](../../../docs/annotation-guideline.md); rerun the baselines.
- **Graded answers:** compare with the judge's grades in `data/evaluation/runs/answers-gold-v1-*.json`
  to measure how far the judge can be trusted.

Record outcomes in `docs/evaluation-status.md` and `docs/changelog.md`, and mark this file done.
