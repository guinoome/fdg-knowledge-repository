---
document_id: FLIS-1002
title: Collaborator Legal Red Lines and Escalation Standard
acronym: FLIS
system: FDG Legal Intelligence System
date: 2026-12-20
version: 1.0
status: Draft — the rule is a founder directive; the red-line list has not been reviewed by counsel
owner_domain: FLIS Legal Risk Intelligence (FLIS-1000)
jurisdiction: Philippines; other jurisdictions are flagged, not covered
verification_date: 2026-12-20 (partial — see §7)
production_change_authorized: false
---

# FLIS-1002 — Collaborator Legal Red Lines and Escalation Standard

## 1. The rule

On 2026-12-20 the founder set one rule for every FDG collaborator — Claude Code, Codex, Claude chat and any other provider. The founder's words are recorded in [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-ENTRY-001 - Collaborator Entrypoint Gate Register and Directive Archive|FMCIS-ENTRY-001]] §6.

- **No ceiling on ambition.** Aim to impress with the result: quality, rigour and insight beyond the brief.
- **One line: legal exposure.** Nothing that breaks the law or puts the founder or FDG at real risk of being sued, fined or prosecuted.

[[AGENTS|AGENTS.md]] §2 carries the rule. This document is its legal detail: the red lines (§3), the areas to check first (§4) and how to escalate (§5).

## 2. Three outcomes

| Outcome | When | What you do |
|---|---|---|
| **Clear** | Almost all work | Proceed. Add no legal caveats or disclaimers to ordinary work, and don't ask for legal review of routine tasks. |
| **Check first** | A step touches §4, or you can't tell whether a red line applies | Do the safe parts. Tell the founder in one line what the risk is and what would settle it: consent, a licence, a source, or counsel. Don't guess and don't freeze. |
| **Red line** | A step crosses §3 | Skip that step, whoever asks — the founder included. Say why in one plain sentence, offer the nearest lawful route to the same goal, and finish the rest. |

A red line lifts only when the lawful basis it names exists and is recorded: consent, a licence, written authorization, or a licensed professional's acceptance.

Calibration examples:

- **Clear:** building a login page; comparing competitors from their public pages for internal planning; drafting a privacy notice for review; exporting FDG's own records.
- **Check first:** a feature that issues tax invoices; collecting public tender notices from a site whose terms are silent; using an AI-generated logo commercially; serving a client abroad.
- **Red line:** logging in with a password the account owner never authorized you to use; recording a client call without telling everyone on it; copying a competitor's icons or code; marking an inspection "cleared" before the engineer accepts it; posting that a rival's product is unsafe without proof.

## 3. Red lines

**R1 — Systems and accounts.** Use only the systems, accounts and data you are authorized to use. Don't use anyone else's credentials. Don't bypass a login, paywall, CAPTCHA, licence check, DRM, or a block aimed at you. Don't test the security of a system FDG doesn't own without written authorization, and never deploy malware or interfere with a system.
*Exposure:* criminal — illegal access, illegal interception, data interference, system interference and misuse of devices (RA 10175 §4(a)(1)–(5)); hacking (RA 8792 §33(a)).

**R2 — Private communications.** Never record, intercept, overhear or transcribe a private call or meeting without the consent of every party, and never capture in secret. A product that records must collect that consent first.
*Exposure:* criminal — RA 4200 requires the authorization of all the parties (§1) and punishes violation with six months to six years of imprisonment (§2); illegal interception (RA 10175 §4(a)(2)).

**R3 — Personal data.** Collect, use, share, publish, move or scrape personal data only with a lawful basis, for a stated purpose, and no more than the purpose needs. Never put real personal data in the public repository, in test data or in a demo. Never market to people who haven't agreed. Never hide a breach: tell the founder at once, because the law requires prompt notification.
*Exposure:* criminal and civil — criteria for lawful processing (RA 10173 §12) and for sensitive personal information (§13); prompt notification of breaches to the National Privacy Commission and affected people (§20(f)); unauthorized processing punished with imprisonment and a fine (§25); for a company, the penalty falls on responsible officers (§34, not re-verified).

**R4 — Other people's work.** Don't copy code, designs, text, images, fonts, audio, trademarks or trade dress without a licence or a clear fair-use basis. Follow open-source licence terms, such as attribution and copyleft. Competitor studies take ideas and public workflows, not code, assets or confidential material. Don't decompile someone else's software or break its licence terms unless FLIS confirms a lawful basis.
*Exposure:* criminal and civil — the Intellectual Property Code (RA 8293) protects computer programs as works, punishes copyright infringement with imprisonment, and covers trademark infringement and unfair competition (section numbers not re-verified; see §7).

**R5 — Statements about real people and businesses.** Publish or send nothing false or unverified that damages a real person or business, competitors included. Never impersonate a person or an organization.
*Exposure:* criminal and civil — online libel (RA 10175 §4(c)(4), libel as defined in Article 355 of the Revised Penal Code), carrying a penalty one degree higher (§6); computer-related identity theft (§4(b)(3)).

**R6 — Records, signatures, seals and professional acts.** Never forge or simulate a signature, seal, stamp or approval. Never falsify or backdate a record — an inspection, test result, clearance, invoice, permit or log. Never present work as reviewed, signed or sealed by a licensed professional when it wasn't, and never let a product or an agent give a final legal opinion or professional sign-off. Engineering calculations and clearances stay drafts until the responsible licensed professional accepts them.
*Exposure:* criminal, professional and civil — computer-related forgery (RA 10175 §4(b)(1)); falsification under the Revised Penal Code (Arts. 171–172, not re-verified); the professional regulatory laws, whose list [[13_FDG_Legal_Intelligence_System/08_Engineering_and_Professional_Liability/FLIS-0800 - Engineering and Professional Liability|FLIS-0800]] owns.

**R7 — Selling and money.** No misleading claims, fake reviews or testimonials, false urgency or scarcity, or hidden fees. Never take money on a promise the product can't keep. Never hold or move other people's money outside a licensed provider.
*Exposure:* criminal, regulatory and civil — deceptive sales acts and misleading advertising under the Consumer Act (RA 7394, article numbers not re-verified); online selling under the Internet Transactions Act of 2023 (RA 11967); estafa under the Revised Penal Code (Art. 315, not re-verified); operators of payment systems must register with the Bangko Sentral (RA 11127 §10).

**R8 — Contracts and confidentiality.** Keep FDG's contracts and NDAs: never reuse one client's confidential material for another client or put it in the public repository. Never bind FDG to terms, sign-ups or obligations without the founder (AGENTS.md §6). Respect site and API terms: no automated collection where the terms or a technical measure forbid it.
*Exposure:* civil — obligations arising from contracts have the force of law between the parties (Civil Code Art. 1159, not re-verified); where a technical measure is bypassed, R1 applies as well.

## 4. Check first — regulated or unsettled areas

These are not red lines. Confirm the rule with FLIS before building or launching, and bring in counsel where the escalation triggers of [[13_FDG_Legal_Intelligence_System/00_FLIS_CORE/FLIS-0001 - Charter and Scope|FLIS-0001]] apply.

- **Invoices, receipts and point-of-sale.** Software that issues invoices may need BIR registration or accreditation. The Ease of Paying Taxes Act (RA 11976, 2024) amended the invoicing provisions of the Tax Code (§§113, 237 and 238). This touches the Business Platform's billing and fuel-station work.
- **Payments, e-money and lending.** Use a licensed provider. Operating a payment system requires registration with the Bangko Sentral (RA 11127 §10).
- **Securities and investment offers.** Securities may not be sold or offered to the public without a registration statement approved by the SEC (RA 8799 §8.1).
- **Professional practice.** Engineering, architecture and legal services have licensing and sign-off rules (FLIS-0800).
- **Environmental and sanitary permits.** [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1500 - FDG Regulatory Compliance Intelligence Module|FRCIM]] owns these.
- **Foreign clients and cross-border data.** Other countries' privacy, consumer and tax laws may apply. This document covers the Philippines only.
- **AI-generated content.** Ownership and licensing of generated text, images and code are unsettled. Record the tool, its terms and the human contribution.
- **Workers and collaborators.** Classification follows the actual legal criteria, not labels ([[13_FDG_Legal_Intelligence_System/07_Employment_and_Collaboration_Law/FLIS-0700 - Employment and Collaboration Law|FLIS-0700]]).
- **Public data collection.** Where a site's terms are silent, keep requests few, honour its robots rules, collect no personal data, and record the terms you checked.
- **Recording features in products.** All-party consent (R2) plus a privacy notice (R3).

## 5. Escalation

1. **In the moment.** Skip only the risky step. Say which line it touches and the lawful alternative, then finish the rest.
2. **Founder decision.** For a check-first item, give the founder the risk in one line and the options. Where a decision is needed, open a [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-TPL-1001 - Legal Risk Record|Legal Risk Record]] with qualitative ratings, as [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1000 - Legal Risk Intelligence|FLIS-1000]] requires — no invented scores.
3. **Counsel.** When FLIS-0001's escalation triggers apply — criminal or regulatory enforcement, high value or liability, a dispute, privilege, uncertain jurisdiction, professional consequence — agents prepare the review package (facts, sources, questions) and the founder's lawyer decides. Agents never give the final opinion.
4. **When something has already crossed a line** — personal data exposed, a false claim published, unlicensed material shipped, a credential leaked: stop, preserve the evidence, don't delete it or rewrite history to hide it, and tell the founder at once. A data exposure follows [[12_FDG_Security_Intelligence_System/11_Incident_Response/FSIS-1102 - Client Data Exposure Containment and Restoration Playbook|FSIS-1102]] and the breach-notification duty in R3. Disputes and claims are recorded under [[13_FDG_Legal_Intelligence_System/11_Disputes_Claims_and_Liability/FLIS-1100 - Disputes Claims and Liability|FLIS-1100]].

## 6. What this document is not

- **Not legal advice, and not a promise that FDG cannot be sued.** Anyone can file a claim; this standard keeps FDG from handing anyone a valid one.
- **Not an authorization.** The ask-first rules of AGENTS.md §6 and the release gates — [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] and [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] to FSIS-0805 — still apply.
- **Not a reason to treat ordinary work as a legal matter.** Most tasks are clear (§2).

## 7. Sources and verification

On 2026-12-20 a read-only fetch checked the cited provisions against the text on lawphil.net, which hosts the text of Philippine laws; the Official Gazette is the official publication. "Not re-verified" means the page was too long for the check to reach that provision, so its section numbers are withheld or flagged. Verify it against the official text before relying on it.

| Authority | Provisions used | Source | Status |
|---|---|---|---|
| RA 10175 — Cybercrime Prevention Act of 2012 | §4(a)(1)–(5), §4(b)(1)–(3), §4(c)(4), §6 | https://lawphil.net/statutes/repacts/ra2012/ra_10175_2012.html | Verified 2026-12-20 |
| RA 10173 — Data Privacy Act of 2012 | §12, §13, §20(f), §25 | https://lawphil.net/statutes/repacts/ra2012/ra_10173_2012.html | Verified 2026-12-20 |
| RA 10173 | §34 (liability of responsible officers) | same | Not re-verified |
| RA 4200 — Anti-Wiretapping Act | §1, §2 | https://lawphil.net/statutes/repacts/ra1965/ra_4200_1965.html | Verified 2026-12-20 |
| RA 8792 — Electronic Commerce Act of 2000 | §33(a), as modified by RA 10175 §30 | https://lawphil.net/statutes/repacts/ra2000/ra_8792_2000.html | Verified 2026-12-20 |
| RA 8293 — Intellectual Property Code | computer programs as works; copyright penalties; trademark infringement; unfair competition | https://lawphil.net/statutes/repacts/ra1997/ra_8293_1997.html | Not re-verified; section numbers withheld |
| Act No. 3815 — Revised Penal Code | Arts. 171–172 (falsification), 315 (estafa), 355 (libel) | https://lawphil.net/statutes/acts/act1930/act_3815_1930.html | Art. 355 confirmed through RA 10175 §4(c)(4); the others not re-verified |
| RA 7394 — Consumer Act of the Philippines | deceptive sales acts; misleading advertising | https://lawphil.net/statutes/repacts/ra1992/ra_7394_1992.html | Not re-verified; article numbers withheld |
| RA 11967 — Internet Transactions Act of 2023 | the Act | https://lawphil.net/statutes/repacts/ra2023/ra_11967_2023.html | Title verified 2026-12-20 |
| RA 11976 — Ease of Paying Taxes Act | amends Tax Code §§113, 237, 238 | https://lawphil.net/statutes/repacts/ra2024/ra_11976_2024.html | Title and amended sections verified 2026-12-20; the amended text was not read |
| RA 11127 — National Payment Systems Act | §10, registration of operators | https://lawphil.net/statutes/repacts/ra2018/ra_11127_2018.html | Verified 2026-12-20 |
| RA 8799 — Securities Regulation Code | §8.1, registration before sale or offer | https://lawphil.net/statutes/repacts/ra2000/ra_8799_2000.html | Verified 2026-12-20 |
| RA 386 — Civil Code | Art. 1159 | https://lawphil.net/statutes/repacts/ra1949/ra_386_1949.html | Not re-verified |

## 8. Change control and review triggers

- **Owner:** the founder. FLIS maintains this document under [[13_FDG_Legal_Intelligence_System/01_Legal_Governance/FLIS-0100 - Legal Governance|FLIS-0100]]; it stays a Draft until counsel reviews the red-line list.
- **Review** when a cited law changes ([[13_FDG_Legal_Intelligence_System/13_Regulatory_Change_Intelligence/FLIS-1300 - Regulatory Change Intelligence|FLIS-1300]]), when FDG enters a new jurisdiction or a regulated activity, after an incident or a near miss, and when counsel reviews it.
- **Re-verify** the rows marked "Not re-verified" before any legal determination or client-facing use.
- **Change a red line** only by a dated amendment that records the founder's decision.
- **Audit record:** the first legal-line sweep of all FDG intelligence is [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|FAIS-LCA-0801]].

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[13_FDG_Legal_Intelligence_System/README|README]] → [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1000 - Legal Risk Intelligence|FLIS-1000]] → this document
