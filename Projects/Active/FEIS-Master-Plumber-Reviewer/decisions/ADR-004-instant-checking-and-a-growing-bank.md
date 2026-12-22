# ADR-004: Instant checking in every exam, and a bank that grows by itself

**Status:** Accepted (owner's request of 2026-12-22) · **Applies from:** app 0.1.1, pack 2

## What the owner asked for

Every exam should work like the Study screen: each answer is marked right or wrong, with the explanation and calculations, and the progress can be followed. Updates should need no manual step, and the bank should keep taking in new board-type questions.

## Decision 1: exams mark each answer at once

- *Check answer* marks the answer, shows the explanation and worked solution, and locks that question. The header keeps a running count of correct, wrong and unchecked answers.
- The timer keeps running while the learner reads. An answer that is chosen but not checked still counts when the exam is submitted.
- This replaces the earlier rule (requirement F7) that hid answers until submission. The cost is that a practice exam feels less like the real one, where no feedback is given. The owner chose learning over simulation.

## Decision 2: new questions come from checked templates, every week

- `scripts/question_templates.py` holds original problem types matched to the 1995 syllabus. `scripts/generate_questions.py` draws new numbers, works out the answer, the usual wrong answers and the solution, and refuses to write anything unless a separately written function gives the same answer and the whole bank validates.
- `.github/workflows/feis-mpr-weekly.yml` adds ten each Monday, runs every check and the app's tests, and publishes the new pack on `main`. Phones install it on their next daily check. It uses no AI service, key or payment.
- At most 240 generated questions stay in the bank. Older ones retire, except those used in a fixed mock exam. Results already on a phone still show them.
- **Limit:** the job makes new numbers for known problem types. New problem types, and new law or code questions, still need someone to write them from a primary source.

## Decision 3: no real past board questions

The app does not collect or copy past board examination questions. No official public source of them was found for this examination, and copies in circulation are of unknown origin and may be protected. Specific points checked on 2026-12-22:

- [RA 8981](https://lawphil.net/statutes/repacts/ra2000/ra_8981_2000.html) Section 15(a) punishes making licensure examination questions known **before** the examination. Section 7(d) has the PRC give **schools** copies of sample questions from recent examinations. We found no clause in it about private persons republishing questions afterwards.
- PRC Resolution No. 2008-462 is [reported by a legal digest](https://jur.ph/law/summary/prohibiting-reproduction-copying-distribution-licensure-exam) to bar unauthorized persons from copying, distributing or possessing test questionnaires. **The resolution's own text has not been read**, so treat this as unconfirmed until counsel or the PRC confirms it.

The lawful substitute is original questions on the official syllabus topics. If the PRC or a school gives written permission to use sample questions, they can be added with that permission recorded as their source.
