# Content governance

How a question gets into the app, who may vouch for it, and how a mistake gets out again. The validator (`scripts/mpr_content.py`, mirrored in the app's `PackValidator`) enforces every rule marked **[enforced]**.

## 1. What a question must carry

Every question has a stable id (`MP-ARI|CODE|SDI|PRP-nnnn`), topic and subtopic, tags, difficulty, classification, 2–6 options keyed A, B, C…, the correct key, an explanation, notes on why each wrong option is wrong, given data, assumptions, formula and worked steps where they apply, and full source metadata: source id, title, edition, exact locator, URL, date accessed, provenance note, review status, reviewer, date last verified and content version. **[enforced]**

Explanations never refer to options by letter, because options are shuffled in exams.

## 2. Review status

| Status | Meaning | Who sets it | Allowed in |
|---|---|---|---|
| `draft` | Written, not checked | Anyone | No pack |
| `ai_checked` | An AI assistant checked the answer against the cited source and recalculated any figure | The AI, with the check recorded | Preview |
| `technically_reviewed` | A qualified person checked the technical content | That person, named in `reviewer` | Preview |
| `code_checked` | A qualified person checked the provision against the authoritative code edition | That person, named | Preview |
| `approved` | A licensed Master Plumber, or someone the founder designates, approves it for release | That person, named, with date | Preview and Release |

An AI can never set `approved`. **[enforced]** A reviewer is recorded by name and role. An approval is never inferred, backdated or attributed to someone who did not give it.

**How a person's review is collected.** `scripts/review_sheet.py` writes a printable sheet of the current pack: every question with the answer marked as right, its explanation, working, notes on the wrong options and source, boxes to tick, the kinds of live exam task, and a sign-off page. An approval makes the reviewer's name and role public, in the app and in this repository, so the sign-off page asks for that consent. Without it the corrections are still used, and the questions stay `ai_checked`. The licence number and the signature stay with the owner and are never committed. If a reviewer asks to be removed, their questions go back to `ai_checked`.

## 3. Sources

- Only sources in the register may be cited. **[enforced]**
- `not_obtained` and `locator_only` sources cannot back a packed question. **[enforced]**
- Law, regulation and code questions carry the verbatim sentence they rely on. **[enforced]**
- Textbooks are cited by section and equation. Their text is not copied.
- The owner's review materials are used only to find topics, and are never cited or reproduced.
- No question claims to be a past board, actual board or PRC-approved question. **[enforced]**: the validator rejects those phrases.

## 4. Calculations

Every calculation question carries a `check` block. `recalc_checks.py` recomputes it: the keyed answer must be within 0.6% of the computed value, and every distractor must differ from it by more than 2%. **[enforced in CI]**

**Generated calculations** (ids from 1001 in each subject, `content/questions/generated.json`) come from the templates in `scripts/question_templates.py`. A template carries the original wording, the formula with its source, the worked steps and the usual mistakes. `generate_questions.py` draws the numbers. The answer is computed by the template and again by a separately written function; a mismatch stops everything. They are `ai_checked`, never more: the template was matched to its source, and no person has reviewed the numbers. A change to a template needs the same care as a change to a question, because it affects every later question of that type.

## 5. Channels and publishing

- **Preview** holds `ai_checked` questions and better. The app shows a preview notice wherever such content appears.
- **Release** holds only `approved` questions. **[enforced]** It is empty today.
- A pack is built by `build_pack.py`, which writes `content/dist/<channel>/pack-vN.json` and a manifest with size and SHA-256. The app refuses a pack whose bytes do not match the manifest, whose channel differs from the one requested, or which fails validation. Content already on the phone is left untouched in that case.
- Changing a pack requires bumping `pack_version`. A phone never installs an older or equal version.
- Packs reach phones only from `main`. Merging to `main` is the founder's decision.
- **Weekly job.** Once on `main`, `.github/workflows/feis-mpr-weekly.yml` adds ten generated questions every Monday, runs every check and the app's tests, and publishes the next preview pack on `main` without a person in between. To stop it, disable the workflow under **Actions** on GitHub. It cannot touch the release channel, because generated questions are never `approved`.

## 6. Corrections

1. A learner taps **Report a problem**. The report is kept on the phone, and the learner may share it by email or chat from Settings. Nothing is sent automatically.
2. The maintainer reproduces the problem against the cited source.
3. The fix increments the question's `content_version`. If the key changes, the old attempts keep the key they were taken with, and the review screen says the question has since been revised.
4. A question that cannot be fixed is removed from the pack. Phones then retire it: it disappears from new sessions, while past results still show it.

## 7. Legal line

No fabricated code provisions or board questions. No past board examination questions, for the reasons in [ADR-004](../decisions/ADR-004-instant-checking-and-a-growing-bank.md). No reproduction of copyrighted review-centre material without a licence. No claim of PRC or Board endorsement. Any paid or public release first goes through FLIS-0602 (consumer, privacy and IP) with real evidence.
