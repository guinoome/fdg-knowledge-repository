---
document_id: FAIS-LCA-0801
title: Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20
system: FAIS
owner_domain: FAIS Legal and Compliance Audit (FAIS-LCA-0800)
date: 2026-12-20
status: IN PROGRESS — sweep findings recorded; dated notes drafted but not yet written to the owner files; independent review not completed
production_change_authorized: false
record_label: TOP-TIER ALTERNATE (Opus 5.5)
---

# FAIS-LCA-0801 — Legal-Line Sweep of FDG Intelligence and Change Register (2026-12-20)

## 1. Why this exists

The founder's directive of 2026-12-20 ([[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-ENTRY-001 - Collaborator Entrypoint Gate Register and Directive Archive|FMCIS-ENTRY-001]] §6) has three parts:

- No ceiling on ambition.
- Nothing that could get the founder or FDG sued, fined or jailed.
- Sweep all intelligence against that line, improve it with short notes, and leave one record so the founder does not have to open each changed file.

The rule is in AGENTS.md §2. The red lines (R1–R8) are in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. This record keeps audit findings separate from remediation (AGENTS.md §4.4).

## 2. Status when the session's usage limit was reached

- **Done:** the files in §3.
- **Sweep reading:** complete. Five read-only workers covered it: four on Sonnet 5.5, one by system group, and an exposure scan of the whole repository on Haiku 5.5.
- **Findings:**
  - 61 from the system-group workers: 3 RISK, 54 GAP and 4 EXPOSURE.
  - 44 rows from the exposure scan, 5 of them rated High.
  - No live secret key was found.
- **Not done:**
  - The dated notes in §5. They were drafted in the session but not yet written to the owner files.
  - The licence texts (§4.2).
  - One sentence for the Core instruction (§5, W4-04).
  - Independent review. The Fable reviewer failed because Fable usage had run out. The same-provider Opus review was stopped when the usage limit was reached, so its result is NOT RUN.

## 3. Changed files

| File | Change |
|---|---|
| AGENTS.md | §2: added the paragraph "No ceiling, one line"; nothing else changed |
| FLIS-1002 | New; Draft, not reviewed by counsel |
| FLIS-1000 | Dated pointer section added |
| FLIS README | Dated pointer section added |
| FMCIS-ENTRY-001 | §3 item 33; §6 entry quoting the founder |
| This file | New |

The founder's personal `~/.claude/CLAUDE.md` also gained a "No ceiling, one line" section. It is local and not in this repository.

## 4. Needs a named founder decision (nothing was changed)

### 4.1 RISK — OmniRoute gateway skills (W4-01 to W4-03)

The files affected are `.claude/skills/omni-providers`, `omni-proxies`, `omni-tunnels`, `omni-sync-cloud`, `omni-api-keys` and `cli-skill-collector`. They document:

- importing, exporting and pooling Claude and Codex logins and web sessions;
- proxy rotation;
- public tunnels;
- revealing keys;
- auto-installing collected skills.

The gateway itself is not installed. The options are:

- add `disable-model-invocation: true` to the 50 gateway skills;
- add the drafted legal-line note to `THIRD_PARTY_NOTICES.md`.

Upstream regeneration would overwrite edits made inside these skills.

### 4.2 RISK — missing licence texts (W4-06)

The repository is public and redistributes these vendored skills, but does not include the licence texts that MIT and Apache-2.0 require. The upstream files were checked at the pinned commits on 2026-12-20:

| Skill | Licence | Copyright line in the upstream LICENSE |
|---|---|---|
| ponytail | MIT | "Copyright (c) 2026 DietrichGebert" |
| anatomia-cc | MIT | "Copyright (c) 2026 Enrique Rocha (@soyenriquerocha)" |
| tdd, diagnosing-bugs, grill-me, handoff, to-spec | MIT | "Copyright (c) 2026 Matt Pocock" |
| egm-* | Apache-2.0 | None; standard text with the placeholder appendix |
| claude-automation-recommender | Apache-2.0 | None; standard text with the placeholder appendix |

Neither Apache-2.0 upstream has a NOTICE file. The fix is to add `.claude/skills/THIRD_PARTY_LICENSES.md`, which is additive. The vendored `supabase-postgres-best-practices` skill in ML-DEP also has no licence file.

### 4.3 Exposures

These are listed by path and type only. No values are reproduced.

- **Hard-coded PDF password** in client-side script: `Projects/Active/AI/FDG Practical Calculators/FDG Practical Calculator Rev. 1.1 (Full)-HVAC.html`. If it is used anywhere else, change it.
- **Seeded logins with a default password:**
  - FMIS `implementation/fmis/services.py`: four accounts, with unsalted SHA-256 hashing at line 406 (confirmed);
  - `Projects/Active/AI/FDG-ERP/restaurant-management-system/app.js`: two accounts.

  Use them for synthetic local data only, and replace them before any networked use.
- **Seven user-uploaded photos are tracked** under `Projects/Active/ML Projects/ML Digital Event Platform (ML-DEP)/.codex-remote-attachments/`. They were not opened and may show people.
- **`files (1)/`:** a ContractorOS benchmark extraction and an upload zip. Confirm the source may be shared.
- **`.claude/settings.local.json` is tracked** and allows `npm install *`. Untrack it and add it to `.gitignore`.
- **The ML-DEP `.codex-origin-main.index`** binary git index is tracked.
- **The founder's own contact details:**
  - the founder's email and a mobile number are in two FDG Solar marketing files;
  - another mobile number appears in five Construction Toolkit files and two audit evidence files.

  This is fine if intended. Whose the second number is has not been verified.
- **FEIS-SOLAR-0007:** a supplier's mobile number, street address and quoted price list. Confirm the supplier allows publication.
- **FBPOIS-SDP-0004 and an FPIS digital-twin document** name a real resort as an example. Confirm that is acceptable, or use a fictional name.
- **About 28 user-profile machine paths** are in tracked files, for example `Projects/Active/FDG Construction Lifecycle Workspace/evidence/c24-p0/p0-verification.json`.

The publishable Supabase keys in the Business Platform are public by design; confirm row-level security under FSIS-0804. Removing a file from main does not remove it from git history, and rewriting history needs separate approval.

## 5. Dated notes drafted, not yet applied

**Format for each note:** append a section headed `## Legal line — 2026-12-20` to the owner file. Its first line links to this record and to FLIS-1002 and says nothing else in the document changed; then come the bullets. Use the canonical file, not compilation or `files (1)` copies. Statutes not checked in the session are labelled "not re-verified".

**Agentic framework, FCMIS and CORE**

- **W1-01** — `03_Agentic Framework/FDG_FOUNDER_SKILL_INTAKE_2026-11-29.md`. Agent Reach: check platform terms; no cookies or logged-in accounts; no personal data (R1, R3, R8).
- **W1-02** — `FCMIS-Viral-Hook-Visual-Signature-Publishing-Intelligence.md`. Topic radar uses official APIs only and stores no commenter data (R3, R8).
- **W1-03** — `FCMIS-Social-Publishing-Routine-Growth-Operations.md`. Covers:
  - savings claims need a stated basis and an FLIS check;
  - identifiable footage needs consent;
  - "engineering reviewed" never implies a seal.

  (R3, R5, R6, R7.)
- **W1-04/05** — `FCMIS-REF-Video-Watch-Multimodal-2026-10-26.md`. Use yt-dlp only where permitted; any call or meeting recording needs every party's consent (R2, R3, R4, R8).
- **W1-06** — CORE-0006 and CORE-0004. Signature and seal blocks show only acts actually performed; tenants upload only logos they own (R4, R6).
- **W1-07** — FDG-CORE-STD-009 (Approved). Watch standards bodies through their public catalogues; copy no paid standard text (R1, R4).
- **W1-08/W4-05** — FREIS_Mandate_and_Method. Reverse engineering means studying public behaviour: no decompiling, no copying, and record the terms checked (R1, R4, R8).
- **W1-09** — FDG-PH-STD-004 and STD-002. Personal data needs a purpose and lawful basis; apply the FSIS gates; cross-border transfers need an FLIS check (R3).

**FEIS, FBIS, FSvIS and FEXIS**

- **W2-02** — FEIP-STD-007 (Approved). Generated drawings are "NOT FOR PERMIT OR CONSTRUCTION" until sealed (R6).
- **W2-03** — FBIS-BP-001. Recording needs every party's express consent (R2).
- **W2-04/12** — FBIS-BP-003. Limits on sources for prospect research; no compliance-opinion service until FLIS confirms who holds the licence (R3, R6, R8).
- **W2-05** — Receipt_OCR_and_Verification_Workflow. Covers the OCR provider's lawful basis, retention and BIR record rules (R3).
- **W2-06** — FBIS-OPS-ATTENDANCE-001, EMPLOYEE-001 and PAYROLL-001 (Approved). Before real employee data: a client processing agreement, a privacy notice, and FLIS-0500 and FLIS-0700 review (R3).
- **W2-07** — PayMongo_Phase_1_Architecture. Use only the licensed provider; FDG holds no funds; check BSP and BIR rules (R7).
- **W2-08** — FEIS-CM-0100. Contract and notice templates are drafts; no legal opinion (R6).
- **W2-09/14** — FEIS-SOLAR-0002. Map and satellite data need licences; label savings ESTIMATED (R4, R7, R8).
- **W2-10** — FBIS-CASE-RE-0001. Read the terms of use, not only robots.txt (R4, R8).
- **W2-11** — FSvIS-KNOW-0001. Client deliverables need sanitising and permission; "Internal" does not mean private (R8).
- **W2-13** — FEXIS-MON-0000. Collect visibility metrics without scraping (R1, R8).

**FWAIS, FPIS and FSIS**

- **W3-01/04/08/15** — FWAIS_Workflow_Pattern_Library. Covers:
  - call-recording consent;
  - an AI voice never claims to be a person;
  - a lawful basis for re-contacting leads;
  - contract review is not a legal opinion;
  - fair collections.

  (R2, R3, R5, R6, R7.)
- **W3-02/09** — 06_FDG_Creative_and_Communication_Studio (Approved). Call recording and calling rules; avatars and voice clones need the person's consent and labels (R2, R3, R5, R8).
- **W3-03** — FWAIS README. DM automations follow FLIS-0900 (2026-10-19 section, item 5) and platform terms (R3, R8).
- **W3-05/20** — FSIS-1403. Camera audio off by default; use only owned cameras and accounts; check vendor terms (R1, R2, R8).
- **W3-17** — FSIS-1102. Notify FLIS at detection; note the NPC deadline (72 hours under NPC Circular 16-03, not re-verified) (R3).
- **W3-14** — FPIS 03_LICENSING/01_Entitlement_Notification_Model. Disclose restricted-mode terms; never block a client's export of its own data (R7, R8).
- **W3-22** — FFI-SRC-002. Review sellers only from first-hand reading; likeness cloning needs consent (R3, R5, R8).

**FBPOIS**

- **W3-06** — FWIS-IMPL-0000. Mailbox intake needs consent and a stated scope (R1, R3).
- **W3-10** — FMIS implementation README. Seeded accounts are for synthetic data only (R1, R3).
- **W3-11** — FWIS-IMPL-0003. Synthetic data only until backups are encrypted (R3).
- **W3-12** — FBPOIS-E2C-0001. Mask people, IDs and security screens in evidence photos (R3).
- **W3-18** — FWIS-SPEC-0010. An in-app signature is not a seal (R6).
- **W3-19** — FWIS-SPEC-0012. SCADA, BMS and PLC access needs written authorization and starts read-only (R1).

**FLIS**

- **W3-13** — FLIS-0600. BIR, BSP, SEC and call-recording rules each need an FLIS entry.
- **W3-16** — FLIS-RCIM-1510. A paid compliance service is decision support only (R6).

**Skills, FMCIS, FPJIS and FAIS**

- **W4-01 to W4-03** — `.claude/skills/THIRD_PARTY_NOTICES.md`. The gateway-skills legal line (R1, R8).
- **W4-04** — the FMCIS-INST-001 Core. One sentence pointing to the legal line. This changes the Claude chat paste text.
- **W4-07** — FPJIS Payment_Blueprint. Use only a licensed provider; FDG holds no funds (R7).
- **W4-08** — Contact_Request_Communication_Blueprint. A lawful basis and an opt-out (R3).
- **W4-09** — 09_Market_Intelligence_Monitoring_Blueprint. Collect only within site terms (R1, R3, R4, R8).
- **W4-10** — 23_Agent_Operated_Customer_Acquisition_Execution_Plan. Contact data, opt-outs and ad-platform terms (R3, R8).
- **W4-11** — Shared_Supabase_Foundation. The client contract must allow shared infrastructure (R3, R8).
- **W4-12** — FMCIS-NEX-002 (Approved). Client drawings go to cloud models only where the NDA allows; check Autodesk's terms; agents apply no seals (R4, R6, R8).
- **W4-13** — FPJIS-FUTURE-0006. Do not probe unlinked routes (R1, R8).
- **W4-15** — FAIS-SDA-0900. Test only with written authorization (R1).

## 6. Not gone through, on purpose

These folders and files are history or copies. Their current owner files carry the notes, and editing a preserved record would falsify it.

- **Conversation compilations:**
  - FWAIS `Conversation_Compilations/`;
  - FPIS `09_Platform_Knowledge_History/`;
  - FAIS `23_Codex_Handover_and_PrePush/`;
  - the FBIS research-pack compilation.
- **Archives:** `13_…/99_ARCHIVE`, `14_…/99_Archive` and `22_…/99_ARCHIVE`.
- **Superseded copy:** the `_OLD` copy of FBIS.
- **Historical audit evidence:**
  - `docs/audits/2026-08-29-pre-github-baseline/`;
  - `docs/audits/2026-09-30-architecture-critical-review/`;
  - `docs/2026-09-07-repository-audit-and-preos-merge.md`;
  - the FBIS `MIGRATION_AUDIT.md`.
- **Duplicate copies:**
  - `files (1)/FDG_upload_G1-G4_2026-11-01/`;
  - the FWAIS `99_Research_Source_Analysis/Repository_Current_*` copies.
- **Text preserved as received:**
  - FMCIS-ENTRY-001 Appendices A and B;
  - FMCIS-INST-001 Appendix A;
  - `CORE-DISCUSSION-LINEAGE.md`.
- **Never opened:** media files, PDFs, spreadsheets, archives and the local-only `.claude/worktrees`.

## 7. Limits

- Most files were checked by keyword search. About 150 were read in full or in large part.
- Some very long lines were cut off in search results.
- `Projects/` was scanned for exposures only, not for sales claims or terms. A claims-and-terms pass should be done before any launch; FLIS-0602 already requires one.
- Statutes are cited only as recorded in FLIS-1002 §7.

**Next permitted action:**

1. Apply §5.
2. Add the licence texts (§4.2).
3. Run the independent review of FLIS-1002 and the AGENTS.md rule.
4. Link this record from FAIS-LCA-0800.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0800 - Legal and Compliance Audit|FAIS-LCA-0800]] → this document
