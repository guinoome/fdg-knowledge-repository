---
document_id: FAIS-LCA-0802
title: Named-Company Study Wording and Project Claims Review 2026-12-27
system: FAIS
owner_domain: FAIS Legal and Compliance Audit (FAIS-LCA-0800)
date: 2026-12-21 (reading); 2026-12-27 (terms and law read, wording edited, tested and reviewed); 2026-12-28 (review fixes; project branch merged)
status: Done for the scope in §2 and §6. Study wording, law citations and project wording are on main. No lawyer has reviewed this work.
production_change_authorized: false
record_label: TOP-TIER ALTERNATE (Opus 5.6). Independent review in §8.
---

# FAIS-LCA-0802 — Named-Company Study Wording and Project Claims Review (2026-12-27)

**You can read this page instead of the changed files.** It lists every file changed, what changed, and what was left alone.

## 1. Why this exists

It finishes items 3 and 4 of [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|FAIS-LCA-0801]] §9.

- **Studies.** This repository is public, so a study that names a company is a publication. Wording that could damage a named business is check-first, even when it is true (R5).
- **Projects.** [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] asks for a check of claims and terms before any launch.

R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]].

## 2. How it ran

- **Reading, 2026-12-21.** Three read-only Sonnet workers, started by Opus 5.5, worked at commit `5270073`. One read 37 studies and method files in full and reported 88 findings. Two covered `Projects/`: they read the customer-facing files, searched the rest, and reported 67 findings.
- **Editing, 2026-12-27.** Opus 5.6 re-read each passage before changing it. The edit scripts refused any passage that was not found exactly once.
- **Terms of use, 2026-12-27.** Read in a normal browser, without an account (§4).
- **Law, 2026-12-27.** Every citation still marked "not re-verified" in FLIS-1002 and in two other documents was read, except the central bank's rules on debt collection (§3.4).
- **Checks.** Links on the changed lines resolve. The added lines contain no email address, phone number, user-profile path or key. The project changes passed the tests in §3.5.
- **Review fixes, 2026-12-28.** The independent review asked for corrections. They are listed in §8.

## 3. Change register

### 3.1 Studies: 25 files reworded

Each ends with a dated line that points here. Dates and sources stayed. Motive, judgement, unneeded personal details and some technical findings went, and two rules about trials became stricter.

| Study | What changed |
|---|---|
| FEIS-CM-RSCH-0001 (Tixu) | The comparison with FDG is about scope only |
| FEIS-CM-RSCH-0002 (ContractorOS) | Two people's names and career details removed (R3). Limits and business model stated plainly. Terms recorded |
| FEIS-SOLAR-0001 (Solset) | Live monitoring described as a roadmap item on its public pages |
| FEIS-SOLAR-0004 (Arka360) | Vendor figures marked as not checked by FDG. Reading date noted |
| FEIS-SOLAR-0005 (Photonik) | Says what its design guide describes, with the date |
| FEIS-SOLAR-0007 (supplier prices) | Phone number and street address removed (R3) |
| FEIS-SOLAR-0008 (SurgePV) | Differences between pages stated with dates. Terms recorded |
| FEIS-SOLAR-0009 (SurgePV and FDG) | FDG's choices written as FDG's own rules. The differences table became a list of FDG test cases |
| FEIS-MNT-RSCH-0001 (Maintenance Ready) | Says what FDG did not check |
| FEIS-QTO-RSCH-0002 (PlanSwift) | Method named as public-information analysis. Licence and use policy recorded. No trial for FDG's own takeoff work |
| FEIS-QTO-RSCH-0003 (Bluebeam) | The same. One inference about past editions removed. Rule added: read by hand |
| FBIS-CASE-BUILDWELL-001 | Renamed. The technical section is now a table of services BuildWell names itself. Terms recorded |
| FBIS-CASE-DAILYS-001 | Family details removed (R3). Sales figure given as the speaker's own, not checked |
| FBIS-CASE-DIZLOG-002 | Renamed. DizLog's statements about other vendors are not repeated. Terms recorded |
| FBIS-CASE-FLEETBASE-001 | Technical notes became a checklist for any FDG pilot |
| FBIS-CASE-GAUZY-001 | FDG's payroll rule stated as FDG's own requirement: approver and preparer are different people |
| FBIS-CASE-GROWTH-001 | The speaker's statements listed as not checked by FDG |
| FBIS-CASE-RE-0001 | Method named as public-information analysis. The BuildWell trial option removed because of its terms |
| FFI-SRC-001 | Instructor's name removed (R3). Page labels described plainly |
| FFI-SRC-002 | Price, member and results wording made neutral. Personal history removed (R3). Access note corrected |
| FFI-SRC-003 | Says what FDG could not tell from the page |
| KANNA study, 2026-11-08 | Behaviour given "as documented", and gaps written as questions to ask |
| KANNA addendum, 2026-12-14 | One technical inference removed. Terms recorded |
| FPJIS-FUTURE-0006 (Sharkware) | Renamed. Two page addresses and some technical inferences removed |
| URCOURSEZ public research | Counts, outcomes and certificates marked as not checked by FDG |

**Two later files.** The Nova Flex study and plan (FEIS-CM-RSCH-0003 and FEIS-CM-0903) were written after the reading in §2. The editor read both in full on 2026-12-28. A person's name and a street address were removed (R3). One sentence now says what the vendor's public pages describe (R5), and one comparison with its packages was dropped. The independent review did not cover them.

### 3.2 Three files renamed

The words "Reverse-Engineering Dossier" suggested work FDG did not do. All links were updated.

| Document | New ending of the name |
|---|---|
| FBIS-CASE-BUILDWELL-001 | Public-Information Analysis |
| FBIS-CASE-DIZLOG-002 | Public-Information Analysis |
| FPJIS-FUTURE-0006 | Benchmark and Public-Site Analysis |

### 3.3 Links and headings: 22 files, and three companion records

Index pages, READMEs and manifests that pointed to the renamed files. Fifteen of them also had the heading "Reverse-engineering benchmarks — 2026-12-14", which now reads "Public-information product benchmarks — 2026-12-14". Four more labels changed in the same way: the method line in the Nex Core index, a heading and a link label in the case-study index, and one line in FBIS-CASE-DIZLOG-001.

Three companion records were brought into line with their studies. The course handover of 2026-11-09 no longer names the instructor (R3). The Sharkware evidence file marks two page addresses as taken out. FEIS-SOLAR-0002 lists only the fields of the reviewed calculator form.

### 3.4 Law and method documents: 6 files

| Document | What changed |
|---|---|
| FLIS-1002, now v1.2 | Every "not re-verified" flag replaced by the section or article number, after reading it. R6 gains the electrical-engineering law, which also governs solar design, and the rule on sealed mechanical plans and quotations. §4 gains an item on selling online. No red line changed |
| FLIS-0800 | Starts the list of professional laws that R6 points to: RA 7920, RA 8495 and RA 4566 |
| FEIS-SOLAR-0000 | Who signs and seals a solar design, who may offer it, who supervises the work, and what the app may say before then |
| FSIS-1102 | The 72-hour breach notice is now cited to the Data Privacy Act's implementing rules, §38(a) |
| FWAIS_Workflow_Pattern_Library | The debt-collection limits in SEC Memorandum Circular No. 18 of 2019 are stated |
| FREIS_Mandate_and_Method | Wording rules for the next study that names a company |

FAIS-LCA-0800, FAIS-LCA-0801 §9 and FAIS-MANIFEST gain pointers to this page.

### 3.5 Projects: 28 files, merged on 2026-12-28

Branch `legal-line/projects-claims-2026-12-21`, four commits. The founder approved the merge on 2026-12-28.

| Area | What changed |
|---|---|
| FDG Business Platform | Trial, price and plan wording says what is open today and what is planned. The account page says what is stored and which services hold it. A notices file covers the nine open-source packages in the sign-in code. Figures from the supplied workbook are labelled with that source. The landing-page decision record gains an amendment, approved with the same merge |
| FDG-FP HydroCal | Described as a prototype calculation aid. Fixed "OK" and "Per Code" tags replaced by labels for what the tool computes. Limits and standpipe values are labelled as the tool's own. The PDF ends in a review record, not a certification. No formula changed |
| FDG Solar marketing drafts | AI images are labelled as illustrations. Savings statements are conditional. The 450 V limit is given as FDG's own design standard |
| FDG Solar upgrade handover | A release rule for the public calculator. The component description lists its fields and what is not built yet |
| FWIS README | Reading Viber or Messenger needs the platform's permission and people's consent first (R2, R3, R8) |
| PCSO and lotto research | Each source's terms are recorded (R8) |
| FBPOIS README | The supplied reference picture is not for a product or marketing |
| Installer skills list | Two skills with non-commercial licences are marked "not for client work" (R4) |
| Construction Management, Scheduling and QTO READMEs | The first says there is no licence yet. The other two date their test results |

**Tests on a copy of the final files.** All eight fuel-station test files passed, and so did four account and platform test files. The payment and billing tests passed 19 of 19. The changed pages were viewed at desktop and phone width. HydroCal ran six calculations and built its PDF without errors. After the review fixes the same tests passed again, the landing page was viewed again, and four HydroCal calculations were run again; its PDF was not rebuilt. No test touched a live service.

**FLIS-0602 result: `FLIS_COMMERCIAL_RELEASE_BLOCKED` for any paid launch from `Projects/`.** The gate needs the founder's business details, published policies and a legal review. This pass supplies none of them.

## 4. Terms of use read on 2026-12-27

These are short paraphrases. "No clause found" is the result of a keyword search, not proof that none exists.

| Site | Terms dated | What matters for FDG |
|---|---|---|
| SurgePV | 2025-08-18 | Bars reverse engineering, copying or reselling the service. No clause found on automated reading |
| PlanSwift licence | 2026-04-21 | Bars reverse engineering, decompiling and derivative works |
| ConstructConnect (owns PlanSwift) | 2026-05-14 | Its use policy bars robots that read faster than a person could, scraping to resell or to train AI, and using its services to develop a competing service without written consent |
| Bluebeam | not shown | Bars reverse engineering, and heavy automated use without written permission |
| BuildWell | 2026-12-25 | Bars reverse engineering, scraping, copying and building a competing product. In force after FDG's reading of 2026-12-09; earlier versions were not checked |
| DizLog | 2026-10-05 | No clause found on automated reading, reverse engineering or competing products |
| KANNA | not recorded | Bars reverse engineering and decompiling. No clause found on automated reading |
| ContractorOS | 2026-12-21 | Members' material may not be shared outside their company or used for a competing product. Bars scraping |
| Solset | May 2024 | No such clause found |
| Photonik | 2025-11-26 | Bars automated access and copying without permission |
| Sharkware | not shown | No such clause found. The licence transfers no source code |
| ContentCreator.com | not shown | Bars copying. One copy for personal, non-commercial use |
| UrCourseZ | not shown | Bars copying and reverse engineering |

**Not read.** Tixu, aivideomastery.site and Curzzo show no terms link on the page checked. Arka360's site refused this PC. The Maintenance Ready page has never been opened.

**Rules from now on (R4, R8)**

- Do not read Photonik, BuildWell, ConstructConnect or Bluebeam pages by script.
- Do not open a trial, account or membership with BuildWell, ConstructConnect (PlanSwift) or ContractorOS to gather material for FDG's own tools. Their written consent, or a lawyer's advice, would change that.

## 5. Findings left as written

**Studies: 13 of 88.** All are sourced statements or public business names.

| Finding | Why it stays |
|---|---|
| FDG's own design targets (FEIS-SOLAR-0004) | It speaks about FDG |
| The supplier's prices (FEIS-SOLAR-0007) | Dated and labelled as the supplier's own |
| Public ad records (FEIS-MNT-RSCH-0001) | Public record, dated |
| What a README, a pull request or a vendor's own page says (FEIS-QTO-RSCH-0001, FBIS-CASE-FLEETBASE-001, FPJIS-FUTURE-0006) | Sourced to that page |
| Customers a vendor shows on its own page (FBIS-CASE-DIZLOG-002) | Labelled as observed |
| Video and transcript records (FBIS-CASE-DAILYS-001, three in FBIS-CASE-GROWTH-001) | They credit the source and say what is unknown, and no text is copied |
| A creator's public brand name (FFI-SRC-002) | It is the name of the business |
| A page read only through a search index (URCOURSEZ) | It already says so |

**Projects: 43 of 67.** Sixteen are internal drafts, sample data or points the files already record. The other 27 need a business fact or concern matters outside this repository.

## 6. Not gone through

- Git history is unchanged, and the archived copies under `files (1)/` were not edited.
- Large source files in `Projects/` were searched, not read line by line.
- FDG's separate project repositories and live sites are outside this register.

## 7. Limits

- This is FDG's own check against FDG's rules. It is not legal advice, and no lawyer has reviewed it.
- The laws were read on lawphil.net. Apart from the two rules named in §3.4, implementing rules, agency issuances and court decisions were not checked.
- **Noticed, not repaired.** The Business Platform build script leaves out `fuel-station/design`. Two pictures on the fuel page and three files in its offline list are therefore missing from a build. The repair needs the owner's approval ([[22_FDG_Audit_Intelligence_System/10_System_and_Software_Audit/FAIS-SSA-1001 - Evidence-First Software Defect Diagnosis and Minimal Repair Protocol|FAIS-SSA-1001]]).

## 8. Independent review

A fresh-context reviewer read every changed file on 2026-12-27 and changed nothing. It was Opus 5.6, the same model and provider as the editor, because Fable 5.2 could not run for lack of credits.

**Verdict: ready with fixes.** It reported 15 findings and one optional point. Each was checked against the files and the law text before anything was changed, and all were right.

- **Ten concern this repository.** Eight are fixed in full and two in part. What is left of those two means deleting files, which needs the founder's approval.
- **Five concern matters outside this repository.**
- **The optional point** (the KANNA study of 2026-11-08) is applied.

The reviewer confirmed the file, study and finding totals, the law paraphrases it checked, and that no personal data or keys were added. It did not check the breach rule in §38(a), the vendors' current terms, how the 67 project findings were sorted, or the tests. Nobody has reviewed the corrections of 2026-12-28 a second time.

## 9. Next permitted actions

1. **Done on 2026-12-28:** the project branch is merged, with the founder's approval. The merge also starts the GitHub Pages workflow, which cannot publish anything while Pages is off.
2. **Lawyer:** review FLIS-1002 v1.2.
3. **Next study that names a company:** follow the wording rules in [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/FREIS_Mandate_and_Method|FREIS_Mandate_and_Method]].

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0800 - Legal and Compliance Audit|FAIS-LCA-0800]] → this document
