# Discovery report

Prepared 2026-12-22 by Claude Code (Opus 5.5, label TOP-TIER ALTERNATE) for brief FDG-EDU-MP-APP-001. It records what was established before building, and what could not be.

## 1. The examination

| Question | Finding | Evidence | Confidence |
|---|---|---|---|
| Governing law | Republic Act No. 1378 (1955), the Plumbing Law | PRC-hosted copy, Sections 1–24 read | Verified (primary) |
| Current rules | Board Resolution No. 03, Series of 2024 (IRR of RA 1378), effective 19 May 2024 | PRC-hosted scan, pages 1, 2, 5, 7–10, 12 read | Verified (primary) |
| Subjects and weights | Plumbing Arithmetic 10%, Plumbing Code 10%, Sanitation, Plumbing Design and Installation 40%, Practical Problems 40% | IRR Rule V Sec. 16. RA 1378 Sec. 13 originally listed five subjects, including oral practical problems | Verified (primary) |
| Passing rating | **Not confirmed.** The app uses 70% as a labelled practice default | Not yet located in a primary text read so far | Open |
| Syllabus | The 1995 syllabus scan on the PRC site could not be read | Unreadable scan | Open |
| Code examined | The Revised National Plumbing Code. **Edition unresolved**: secondary sources describe a 1999 code, while IRR Sec. 3(p) names an "RNCP-2009 edition" | IRR text, plus secondary references | Open, and it blocks code questions |

## 2. Sources for questions

Primary, verified: RA 1378, the 2024 IRR, NIST SP 811 (unit conversions). Secondary, verified and cited only: three OpenStax textbooks (fluid statics, continuity, pump power, percent and volume). Full detail is in the [source register](../content/sources/source-register.md).

## 3. The owner's materials

The two archives the owner supplied were inspected outside the repository. Their files were listed, and selected files were extracted with a path-traversal guard. They contain review-centre weekly modules, RNPCP modules, preboard examinations with answer keys, reference copies and images. All are third-party works.

**Decision:** they are recorded as `SRC-OWNER-MATERIALS`, `locator_only`. They are used to see which topics candidates are drilled on and which provisions to look up in primary sources. Nothing from them is copied into questions, committed, bundled or presented as exam content. The preboard questions and answer keys are not used at all.

## 4. What was built on that basis

- 41 original questions: Plumbing Arithmetic 10, Plumbing Code 11 (from RA 1378 and the IRR), Sanitation, Design and Installation 10, Practical Problems 10. All are `ai_checked`, and every one of the 15 calculation checks recomputes.
- 3 draft questions that depend on the RNPCP, held out of every pack.
- 7 sets: 4 topic sets, 2 mock exams of 20, 1 mixed set.

## 5. Risks and limits

1. **No human technical review yet.** Every question is AI-checked only, which the app says on every preview screen.
2. **Plumbing Code coverage is thin** until the RNPCP edition is resolved. It is the largest content gap.
3. **Passing rating unconfirmed.** It is presented strictly as a practice setting.
4. **Commercial use of government texts** needs counsel's confirmation before any paid release (RA 8293 Sec. 176).
5. **No device testing.** The build PC has no free memory for an emulator, so tests run on CI with Robolectric.

## 6. Next actions

1. A licensed Master Plumber reviews the 41 questions. Approved ones move to the release channel.
2. Resolve the RNPCP edition and obtain an authoritative copy, then write code questions with verbatim quotes.
3. Confirm the official passing rating from a primary source.
4. Test on a real Android phone (TalkBack, font scale, reboot during an exam).
