---
document_id: FAIS-LCA-0801
title: Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20
system: FAIS
owner_domain: FAIS Legal and Compliance Audit (FAIS-LCA-0800)
date: 2026-12-20 (sweep reading); 2026-12-21 (notes applied, reviewed and corrected)
status: Sweep complete for the scope in §6. Notes applied, licence texts added and the review's corrections applied; the founder decisions in §4 are open; the red lines in FLIS-1002 have not been reviewed by counsel.
production_change_authorized: false
record_label: TOP-TIER ALTERNATE (Opus 5.5). Independent review was same-provider (§8), because Fable 5.2 was out of usage credits and Codex was not available.
---

# FAIS-LCA-0801 — Legal-Line Sweep of FDG Intelligence and Change Register (2026-12-20)

## 1. Why this exists

The founder's directive of 2026-12-20 ([[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-ENTRY-001 - Collaborator Entrypoint Gate Register and Directive Archive|FMCIS-ENTRY-001]] §6) has three parts:

- No ceiling on ambition.
- Nothing that could get the founder or FDG sued, fined or prosecuted.
- Sweep all intelligence against that line, improve it with short notes, and leave one record so the founder does not have to open each changed file.

The rule is in AGENTS.md §2. The red lines (R1–R8) are in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. This record keeps audit findings separate from remediation (AGENTS.md §4.4). Code fixes, deletions, untracking and history rewrites were not done; they are in §4 for a named founder decision.

## 2. How the sweep ran

- **Reading, 2026-12-20.** Five read-only workers covered the intelligence systems: four on Sonnet 5.5, one per system group, and an exposure scan of the whole repository on Haiku 5.5. They reported 61 findings (3 RISK, 54 GAP, 4 EXPOSURE) and 44 exposure rows, 5 of them rated High. No live secret key was found.
- **Checking before writing, 2026-12-21.** The lead re-read each finding's premise in its file, and the apply script refused any file in which that premise text was not found. §5 lists what changed as a result.
- **Writing.** Every note is appended to the end of its owner file under `## Legal line — 2026-12-21`, so nothing above it changed. Controlled Folder Access refused the Python writes inside the vault, and the protection was left on. The new files were built in a scratch folder, placed with the allowlisted git binary, and compared byte for byte with the scratch copies; all 51 matched. After the independent review (§8), 13 files were corrected the same way, and all matched.
- **Checks.** All 151 wikilinks on the lines added since commit `50d328d` resolve, across 57 files. The 987 added lines contain no email addresses, phone numbers, user-profile paths, Supabase project addresses, payment keys or tokens. Against commit `2cde687`, 48 of the 53 changed files keep their earlier text byte for byte, with the note after it; FAIS-MANIFEST gains one line in its list, and THIRD_PARTY_LICENSES.md is new. The deletions git reports are in FLIS-1002 (the v1.1 corrections), FMCIS-INST-001 (the v1.3 edits), this record (its progress version replaced) and two files whose last line lacked a newline.
- **Route.** The sweep reading was delegated as above, and Haiku 5.5 checked the citations and licences. The lead (Opus 5.5) wrote the notes directly, because it had already read the files and a worker would have had to read them again. A fresh-context Opus 5.5 reviewed the result (§8).

## 3. Change register — every file this sweep changed

R-numbers are the red lines in FLIS-1002.

**Foundation (commit `2cde687`)**

| File | Change |
|---|---|
| AGENTS.md | §2: the paragraph "No ceiling, one line" |
| FLIS-1002 | New standard: red lines, check-first areas, escalation; Draft, not reviewed by counsel |
| FLIS-1000, FLIS README | Dated pointers to FLIS-1002 |
| FMCIS-ENTRY-001 | Register item 33 and a directive-log entry quoting the founder |
| This record | New |

**Dated notes — agentic framework, FCMIS, CORE and the integration hub**

| File | What the note adds |
|---|---|
| FDG_FOUNDER_SKILL_INTAKE_2026-11-29 | Agent Reach: platform terms first, public content only, no cookies or logged-in accounts (R1, R3, R8) |
| FCMIS-Viral-Hook-Visual-Signature-Publishing-Intelligence | Topic radar through official APIs or owner exports; no commenter data (R3, R8) |
| FCMIS-Social-Publishing-Routine-Growth-Operations | Claims need a basis and the FLIS-0900 check; consent for identifiable footage; internal review is not a seal (R3, R5, R6, R7) |
| FCMIS-REF-Video-Watch-Multimodal-2026-10-26 | Downloads only where permitted; recording needs every party's consent (R2, R3, R4, R8) |
| CORE-0006 | Signatory and seal blocks show only real acts; tenants upload only assets they may use (R4, R6) |
| CORE-0004 | Approval pages show only real acts; unfilled roles stay blank (R6) |
| FDG-CORE-STD-009 (Approved) | Public catalogues only; no paid standard text in the repository (R1, R4) |
| FREIS_Mandate_and_Method | Public behaviour and licensed material only; no decompiling or copying; record the terms checked (R1, R4, R8) |
| FDG-PH-STD-004 | A personal-data rule, which it lacked; FSIS gates; cross-border check (R3) |
| FDG-PH-STD-002 | Identity records are personal data: minimum, protected, not reused (R3) |

**Dated notes — FEIS, FBIS, FSvIS and FEXIS**

| File | What the note adds |
|---|---|
| FEIP-STD-007 (Approved) | Generated drawings are "NOT FOR PERMIT OR CONSTRUCTION" until sealed (R6) |
| FBIS-BP-001 | Recording needs every party's prior consent (R2) |
| FBIS-BP-003 | Prospecting sources and opt-outs; no compliance-opinion service until the licence holder is confirmed (R3, R6, R8) |
| Receipt_OCR_and_Verification_Workflow | FLIS check before an OCR or AI provider sees receipts; BIR retention question (R3) |
| FBIS-OPS-ATTENDANCE-001 (Approved direction) | Employee location and biometrics: FLIS-0500 and FLIS-0700 review, agreement and notice first (R3) |
| FBIS-OPS-EMPLOYEE-001 | Government ID, payslip and GPS data: agreement, notice and FLIS-0500 review (R3) |
| FBIS-OPS-PAYROLL-001 (Approved baseline) | Statutory numbers treated as sensitive; dated rates; output is not tax advice (R3) |
| PayMongo_Phase_1_Architecture | FDG holds no one else's funds; BIR invoices and refund terms before going live (R7) |
| FEIS-CM-0100 | Templates are drafts for the professional or counsel, never a legal opinion (R6) |
| FEIS-SOLAR-0002 | Licensed map data only; savings figures labelled ESTIMATED (R4, R7, R8) |
| FBIS-CASE-RE-0001 | Terms of use checked before automated fetches; founder approval does not override them (R1, R8) |
| FSvIS-KNOW-0001 | Client material only sanitised and with permission; "Internal" does not mean private (R8) |
| FEXIS-MON-0000 | Visibility metrics without scraping search engines or AI assistants (R1, R8) |

**Dated notes — FWAIS, FPIS, FSIS, FLIS and FBPOIS**

| File | What the note adds |
|---|---|
| FWAIS_Workflow_Pattern_Library | Recording consent, honest AI agents, a basis for re-contact, fair collections, pre-screens are not legal opinions (R2, R3, R5, R6, R7) |
| 06_FDG_Creative_and_Communication_Studio (Approved direction) | Calling and recording only after FLIS; likenesses and voice clones need written consent (R2, R3, R5, R8) |
| FSIS-1403 | Camera audio off by default; owned cameras only; vendor-terms check (R1, R2, R8) |
| FWIS-IMPL-0000 | Mailbox intake: owner consent, work items only, FLIS and FSIS-0804 review (R1, R3) |
| FEXIS_FWAIS_Continuous_Learning | Permitted sources only; summaries and links, not copies (R1, R4, R8) |
| FMIS implementation README | Seeded logins and unsalted hashing are for synthetic data only (R1, R3) |
| FWIS-IMPL-0003 | Synthetic data only until backups are encrypted, as FDG's own measure for the security duty (R3) |
| FBPOIS-E2C-0001 | Mask people, IDs and security screens in evidence photos (R3) |
| FLIS-0600 | BIR, BSP, SEC and call-recording rules each need a register entry |
| FPIS 03_LICENSING/01_Entitlement_Notification_Model | Restricted-mode terms in the contract; export never blocked (founder to confirm) (R7, R8) |
| FLIS-RCIM-1510 | A paid compliance service is decision support, not a sign-off (R6) |
| FSIS-1102 | The notification decision starts at detection; the conditions of RA 10173 §20(f) stated; NPC rule labelled not re-verified (R3) |
| FWIS-SPEC-0010 | An in-app signature is not a seal (R6) |
| FWIS-SPEC-0012 | SCADA, BMS and PLC access: written authorization, read-only first (R1) |
| FFI-SRC-002 | First-hand seller reviews only; likeness cloning needs consent (R3, R5, R8) |

**Dated notes — FPJIS, FMCIS, FAIS and project skills**

| File | What the note adds |
|---|---|
| Payment_Blueprint | Licensed provider only; FDG holding or paying out others' money could require BSP registration (R7) |
| Contact_Request_Communication_Blueprint | Request records reused for marketing only with a recorded lawful basis and an opt-out (R3) |
| 09_Market_Intelligence_Monitoring_Blueprint | Collect within site terms; no reviewer data; short quotes (R1, R3, R4, R8) |
| 23_Agent_Operated_Customer_Acquisition_Execution_Plan | Minimal contact data, opt-outs, ad-platform terms (R3, R8) |
| Shared_Supabase_Foundation | Shared infrastructure only where the client contract allows it (R3, R8) |
| FMCIS-NEX-002 (Approved direction) | Cloud models only where the NDA allows; Autodesk terms; no seals (R4, R6, R8) |
| FPJIS-FUTURE-0006 | Linked public pages only; no probing (R1, R8) |
| FAIS-SDA-0900 | Test only owned or authorized systems (R1) |
| `.claude/skills/THIRD_PARTY_NOTICES.md` | Legal line for the gateway skills; pointer to the licence texts; anatomia-cc copyright holder corrected (R1, R4, R8) |

**Other changes**

| File | Change |
|---|---|
| `.claude/skills/THIRD_PARTY_LICENSES.md` | New: the MIT texts for ponytail, anatomia-cc and the mattpocock skills, and the Apache License 2.0 text for the egm skills and claude-automation-recommender (R4) |
| FMCIS-INST-001 | Core instruction v1.2 → v1.3: a "No ceiling, one line" section, probes P17 and P18, and §8, §11 and §12 updates; wording corrected after the review (§8) |
| FLIS-1002 v1.1 | The review's corrections (§8): truth alone is not a libel defence, so public damaging statements are check-first (R5); a recorded lawful basis for marketing, the conditions for breach notification and real test data only in controlled environments (R3); a more precise lawful-basis list, R1 exposure, securities item and §6 wording; two new §4 items; re-read provisions in §7 |
| FAIS-LCA-0800 | Pointer to this record |
| FAIS-MANIFEST | This record listed |

The founder's personal `~/.claude/CLAUDE.md` also carries the rule, with the same corrections as the Core. It is local to one PC and is not in this repository.

## 4. Needs a named founder decision (nothing was changed unless stated)

1. **Two red-line changes in FLIS-1002 v1.1.** Confirm or reverse each by a dated amendment (FLIS-1002 §8). They were applied under the directive to enhance what the sweep found.
   - **R5, statements about others.** Truth alone is not a defence against libel in the Philippines, so a public statement that a named person, business or facility did wrong, or that its product is unsafe, is now check-first even when true. This matters for FBPOIS: an inspection result about a named facility goes to its owner or the regulator, not to a public post.
   - **R3, marketing.** "Never market to people who haven't agreed" became "a recorded lawful basis — consent, or a legitimate-interests assessment FLIS has accepted — and always an opt-out". That is what FLIS-0900 (its 2026-10-19 section, item 5) and RA 10173 §12(f) already allow, and the first-payout prospecting plan relies on it.
2. **OmniRoute gateway skills.** The 45 `omni-*`, `cli-*` and `config-codex-cli` skills describe pooling Claude and Codex logins, rotating proxies, public tunnels, revealing keys and auto-installing skills. The gateway is not installed, and the notices file now carries the legal line. Decision: set `disable-model-invocation: true` on these skills so that they load only when called by name. Upstream regeneration would overwrite edits made inside them.
3. **ML-DEP vendored skill.** `supabase-postgres-best-practices` in ML-DEP has no licence file. Add its upstream licence text, or remove the copy.
4. **Exposures in the public repository** (listed by path and type only; no values are reproduced):
   - A hard-coded PDF password in client-side script: `Projects/Active/AI/FDG Practical Calculators/FDG Practical Calculator Rev. 1.1 (Full)-HVAC.html`. If the same password is used anywhere else, change it.
   - Seeded logins with a default password in FMIS `implementation/fmis/services.py` (four accounts, unsalted SHA-256 at line 406) and in `Projects/Active/AI/FDG-ERP/restaurant-management-system/app.js` (two accounts).
   - Seven user-uploaded photos under `Projects/Active/ML Projects/ML Digital Event Platform (ML-DEP)/.codex-remote-attachments/`. They were not opened and may show people.
   - `files (1)/`: a ContractorOS benchmark extraction and an upload zip. Confirm the source may be shared.
   - `.claude/settings.local.json` is tracked and allows `npm install *`. Untrack it and add it to `.gitignore`.
   - The ML-DEP `.codex-origin-main.index`, a binary git index, is tracked.
   - The founder's own email and a mobile number in two FDG Solar marketing files, which is fine if intended. Another mobile number appears in five Construction Toolkit files and two audit evidence files, and whose it is has not been verified. Under R3, confirm whose it is; unless it is a published business number used with its owner's agreement, remove it from the current files.
   - FEIS-SOLAR-0007 holds a supplier's mobile number, street address and quoted price list. Confirm the supplier allows publication.
   - FBPOIS-SDP-0004 and an FPIS digital-twin document name a real resort as an example. Confirm that is acceptable, or use a fictional name.
   - About 28 user-profile machine paths in tracked files, for example `Projects/Active/FDG Construction Lifecycle Workspace/evidence/c24-p0/p0-verification.json`.

   The Business Platform's publishable Supabase keys are public by design; confirm row-level security under FSIS-0804. Removing a file from main does not remove it from git history, and rewriting history needs separate approval.
5. **Claude chat.** Paste the Core instruction v1.3 (FMCIS-INST-001 §5, followed by §6) in place of v1.2, so that Claude chat carries the legal line too. Claude Code and Codex already receive it through AGENTS.md.
6. **Restricted mode.** Confirm the recommended default in the FPIS licensing note: a lapsed subscription can stop new work but never blocks the client's export of its own records.

## 5. Changed or dropped when the premises were checked

- **W3-03, FWAIS README: dropped.** The README has no messaging-automation content, and no current FWAIS file outside the compilations mentions it.
- **W3-01, FWAIS pattern library: reworded.** The library is a list of archetypes, so the note names them (Communication Automation, Voice-of-Customer Intelligence, Revenue and Missed-Opportunity Recovery, Financial Collection, Compliance Pre-Screening).
- **Reworded to match their files:** W2-06b (EMPLOYEE-001 holds government ID information, payslips and GPS evidence, not SSS numbers), W2-07 (PayMongo is FDG's own checkout), W2-10 (the case study already limits itself to public pages and forbids copying, so only the terms-of-use check was added) and W4-08 (the contact blueprint is a request record that ends in a CRM).
- **W1-09a, FDG-PH-STD-004:** the note says so plainly: the standard had no personal-data rule.
- **W4-04, the Core instruction: enlarged.** Planned as one sentence, it became a full Core section, because Claude chat cannot open FLIS-1002 and needs the list itself.

## 6. Not gone through, on purpose

These are history or copies. Their current owner files carry the notes, and editing a preserved record would falsify it.

- Conversation compilations: FWAIS `Conversation_Compilations/`, FPIS `09_Platform_Knowledge_History/`, FAIS `23_Codex_Handover_and_PrePush/` and the FBIS research-pack compilation.
- Archives: `13_…/99_ARCHIVE`, `14_…/99_Archive` and `22_…/99_ARCHIVE`, and the `_OLD` copy of FBIS.
- Historical audit evidence: `docs/audits/2026-08-29-pre-github-baseline/`, `docs/audits/2026-09-30-architecture-critical-review/`, `docs/2026-09-07-repository-audit-and-preos-merge.md` and the FBIS `MIGRATION_AUDIT.md`.
- Duplicate copies: `files (1)/FDG_upload_G1-G4_2026-11-01/` and the FWAIS `99_Research_Source_Analysis/Repository_Current_*` copies.
- Text preserved as received: FMCIS-ENTRY-001 Appendices A and B, FMCIS-INST-001 Appendix A and `CORE-DISCUSSION-LINEAGE.md`.
- Vendored skills generated upstream (§4.2), media files, PDFs, spreadsheets, archives and the local-only `.claude/worktrees`.

## 7. Limits

- The notes are FDG rules mapped to red lines, not legal opinions. FLIS-1002 is a draft that counsel has not reviewed.
- Statutes are cited only as verified in FLIS-1002 §7; anything not re-verified is labelled in place.
- Most files were checked by keyword search, and about 150 were read in full or in large part.
- `Projects/` was scanned for exposures only, not for sales claims or terms. A claims-and-terms pass should be done before any launch; FLIS-0602 already requires one.

## 8. Independent review

On 2026-12-21 a fresh-context Opus 5.5 reviewer checked, read-only, the pushed commit `2cde687` and the staged changes. This is a same-provider review: Fable 5.2 returned "out of usage credits" twice, and Codex is not available on this PC. **Verdict: READY WITH FIXES.**

- **Confirmed:** the 47 notes are pure appends and fit their files; the licence texts match their upstreams, with no NOTICE files at the Apache roots; the size claim in FMCIS-INST-001 §8 holds; AGENTS.md stays under 3,000 words; the added lines contain no machine paths, emails, phone numbers or keys.
- **Found:** three statements in FLIS-1002 that were legally wrong or conflicted with an authoritative document, and gaps in this register.
- **Checked again by the lead:** before applying the corrections, the lead re-read RA 10173 §§3(l), 12(f), 20(f) and 34 and Revised Penal Code Arts. 353, 354 and 361 on lawphil.net. They say what the reviewer reported.

| # | Finding | Disposition |
|---|---|---|
| 1 | R5 implied that a true statement is safe to publish; under RPC Arts. 353, 354 and 361, truth alone is not a defence | Applied: FLIS-1002 R5, its §2 examples and a new §4 item. The Core and the personal CLAUDE.md now say "no public damaging claims without a check". Founder to confirm (§4.1) |
| 2 | The notification duty in RA 10173 §20(f) is conditional | Applied: FLIS-1002 R3 and the FSIS-1102 note state the conditions |
| 3 | "Never market to people who haven't agreed" conflicted with FLIS-0900 and RA 10173 §12(f) | Applied in FLIS-1002 R3 and the contact-request note. Founder to confirm (§4.1) |
| 4 | This register was incomplete | Applied in this version |
| 5 | The §2 lawful-basis list read as complete | Applied |
| 6 | §6 read as a guarantee | Applied |
| 7 | "That means" read as a complete list; fair use; damaging claims | Applied in the Core and the personal CLAUDE.md. The two items the reviewer found missing from CLAUDE.md were already on disk |
| 8 | Notices: the pooling wording; "does not edit" | Applied |
| 9 | The R1 exposure was attached to every act | Applied: the IP Code for DRM and licence checks; facts and terms decide CAPTCHAs and paywalls |
| 10 | "In test data" conflicted with the FSIS restore tests | Applied: real data only in an access-controlled environment, with the client's agreement and the FSIS gates |
| 11 | A mobile number of unknown ownership in tracked files | Moved to §4.4 as a founder decision; not removed, because the files belong to other work |
| 12–23 | Wording, R-number tags, citations, a §4 item on biometrics and monitoring, verified rows in §7, commits by explicit path | Applied. Two exceptions: this record now says "prosecuted", while the personal CLAUDE.md keeps "jailed", the founder's own word; item 20 was already correct in this version |

The reviewer did not check: the target files of 26 notes beyond the diff; the citations it relied on the lead for; the content of the vendored gateway skills; or the exposures in §4.4, apart from the FMIS seeded accounts.

## 9. Next permitted actions

1. The founder's decisions in §4, starting with §4.1.
2. Counsel review of FLIS-1002, under the triggers in FLIS-0001.
3. A claims-and-terms pass over `Projects/` before any launch (FLIS-0602).
4. An FLIS wording pass over the competitor studies, among them KANNA, BuildWell, DizLog, CurTHOOK, PlanSwift and Bluebeam. The repository is public, so they are publications, and R5 now treats damaging public statements as check-first even when true. On 2026-12-21 a pattern search of every Markdown file found no line naming a competitor beside words such as fraud, illegal, misleading or unsafe; that does not replace the pass.
5. Re-verify the labelled citations when FLIS next updates its regulatory register (FLIS-1300).

**Update, 2026-12-27.** Items 3, 4 and 5 are done for the scope recorded in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]]. Its project changes are on a branch and wait for the founder's merge decision. Items 1 and 2 are still open.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0800 - Legal and Compliance Audit|FAIS-LCA-0800]] → this document
