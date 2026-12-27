---
document_id: FLIS-1002
title: Collaborator Legal Red Lines and Escalation Standard
acronym: FLIS
system: FDG Legal Intelligence System
date: 2026-12-20
version: 1.2
status: Draft — the rule is a founder directive; the red-line list has not been reviewed by counsel
owner_domain: FLIS Legal Risk Intelligence (FLIS-1000)
jurisdiction: Philippines; other jurisdictions are flagged, not covered
verification_date: 2026-12-20, with provisions read on 2026-12-21 and 2026-12-27 (see §7)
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

A red line lifts only when the lawful basis it names exists and is recorded — for example consent; a contract, a legal duty or another basis under RA 10173 §12; a licence, or a fair-use basis FLIS has confirmed; written authorization; or a licensed professional's acceptance.

Calibration examples:

- **Clear:** building a login page; comparing competitors from their public pages for internal planning; drafting a privacy notice for review; exporting FDG's own records.
- **Check first:** a feature that issues tax invoices; collecting public tender notices from a site whose terms are silent; using an AI-generated logo commercially; serving a client abroad; a public post that a named facility failed an inspection, even when it did.
- **Red line:** logging in with a password the account owner never authorized you to use; recording a client call without telling everyone on it; copying a competitor's icons or code; marking an inspection "cleared" before the engineer accepts it; posting an unverified claim that a rival's product is unsafe.

## 3. Red lines

**R1 — Systems and accounts.** Use only the systems, accounts and data you are authorized to use. Don't use anyone else's credentials. Don't bypass a login, paywall, CAPTCHA, licence check, DRM, or a block aimed at you. Don't test the security of a system FDG doesn't own without written authorization, and never deploy malware or interfere with a system.
*Exposure:* criminal — illegal access, illegal interception, data interference, system interference and misuse of devices (RA 10175 §4(a)(1)–(5)); hacking (RA 8792 §33(a)). Getting around DRM or a licence check also engages the IP Code: infringement by circumventing an effective technological measure draws the maximum penalty and doubled damages (RA 8293 §§216.1(b) and 217.2, as amended by RA 10372); for CAPTCHAs and paywalls, the exposure depends on the facts and on the site's terms (R8).

**R2 — Private communications.** Never record, intercept, overhear or transcribe a private call or meeting without the consent of every party, and never capture in secret. A product that records must collect that consent first.
*Exposure:* criminal — RA 4200 requires the authorization of all the parties (§1) and punishes violation with six months to six years of imprisonment (§2); illegal interception (RA 10175 §4(a)(2)).

**R3 — Personal data.** Collect, use, share, publish, move or scrape personal data only with a lawful basis, for a stated purpose, and no more than the purpose needs. Never put real personal data in the public repository or in a demo; test with real data only in an access-controlled environment, with the client's agreement and the FSIS gates. Never send marketing to a person without a recorded lawful basis — consent, or a legitimate-interests assessment FLIS has accepted (RA 10173 §12(f); FLIS-0900, 2026-10-19 section, item 5) — and always honour an opt-out. Never hide a breach: tell the founder at once. The law requires prompt notification of the National Privacy Commission and the people affected when sensitive personal information, or information that could enable identity fraud, is reasonably believed to have been acquired by an unauthorized person and that is likely to give rise to a real risk of serious harm (RA 10173 §20(f)); counsel decides whether a breach meets that test.
*Exposure:* criminal and civil — the duty to tell people, before their data is entered or at the next practical opportunity, what is collected, why, who receives it, how long it is kept, who controls it and what their rights are, with exceptions such as an obvious purpose (RA 10173 §16(b)); criteria for lawful processing, including legitimate interests (RA 10173 §12(f)), and for sensitive personal information (§13); sensitive personal information includes identifiers issued by government agencies, such as social security numbers and tax returns (§3(l)(3)), and does not name biometrics, which FDG treats as high-risk; prompt notification of qualifying breaches to the National Privacy Commission and the people affected (§20(f)), within 72 hours under the Act's implementing rules (§38(a)); unauthorized processing punished with imprisonment and a fine (§25); for a company, the penalty falls on the responsible officers (§34).

**R4 — Other people's work.** Don't copy code, designs, text, images, fonts, audio, trademarks or trade dress without a licence or a clear fair-use basis. Follow open-source licence terms, such as attribution and copyleft. Competitor studies take ideas and public workflows, not code, assets or confidential material. Don't decompile someone else's software or break its licence terms unless FLIS confirms a lawful basis.
*Exposure:* criminal and civil — the Intellectual Property Code (RA 8293, as amended by RA 10372) protects works, computer programs included, from the moment they are created (§172.1). Infringement brings damages (§216) and, for a first offence, one to three years of imprisonment plus a fine of ₱50,000 to ₱150,000 (§217.1). Knowingly inducing or materially contributing to someone else's infringement is infringement too (§216(c)). Trademark infringement (§155) and unfair competition (§168) carry two to five years plus ₱50,000 to ₱200,000 (§170). Fair use is judged on four factors, and decompiling may qualify where it serves to make an independently created program work with others (§185.1).

**R5 — Statements about real people and businesses.** Publish or send nothing false or unverified that damages a real person or business, competitors included, and never impersonate a person or an organization. Truth alone is not a defence in the Philippines, so any public statement that a named person, business or facility did wrong, or that its product is defective or unsafe, is check-first (§4); the usual safer route is a private report to the owner or the regulator, which can be a privileged communication (RPC Art. 354(1)).
*Exposure:* criminal and civil — libel is a public and malicious imputation of a crime, vice or defect, real or imaginary (RPC Art. 353); every defamatory imputation is presumed malicious, even if true, unless good intention and justifiable motive are shown, and privileged communications are the exception (Art. 354); truth acquits only with good motives and justifiable ends, and proof of it is admitted only where the imputation is of a crime or concerns a government employee's official duties (Art. 361); written libel carries prisión correccional in its minimum and medium periods, a fine of ₱40,000 to ₱1,200,000, or both, besides the civil action (Art. 355, as amended by RA 10951); online libel (RA 10175 §4(c)(4), by reference to Art. 355) carries a penalty one degree higher (§6); computer-related identity theft (§4(b)(3)).

**R6 — Records, signatures, seals and professional acts.** Never forge or simulate a signature, seal, stamp or approval. Never falsify or backdate a record — an inspection, test result, clearance, invoice, permit or log. Never present work as reviewed, signed or sealed by a licensed professional when it wasn't, and never let a product or an agent give a final legal opinion or professional sign-off. Engineering calculations and clearances stay drafts until the responsible licensed professional accepts them.
*Exposure:* criminal, professional and civil — computer-related forgery (RA 10175 §4(b)(1)); falsification under the Revised Penal Code (Arts. 171–172, with a fine of up to ₱1,000,000 as amended by RA 10951); the professional regulatory laws, whose list [[13_FDG_Legal_Intelligence_System/08_Engineering_and_Professional_Liability/FLIS-0800 - Engineering and Professional Liability|FLIS-0800]] owns.
*Electrical work, solar included:* only a professional electrical engineer may seal electrical plans (RA 7920 §31(a)). No electrical installation may start until its plans are prepared by or under a professional electrical engineer, signed and sealed by that engineer, and covered by a construction permit (§34). Offering electrical design without the licence is also barred (§§2(a)(2), 32(a)). Breach carries a fine of ₱10,000 to ₱50,000, imprisonment of six months to five years, or both (§40). FDG reads "electrical wiring, equipment or system" as covering solar PV, battery and hybrid systems. *Mechanical work:* the plans, and the proposals and quotations to supply and fabricate mechanical equipment and fire protection systems, are signed and sealed by a professional mechanical engineer (RA 8495 §35). A licence belongs to a person, never to a company (RA 7920 §35; RA 8495 §36).

**R7 — Selling and money.** No misleading claims, fake reviews or testimonials, false urgency or scarcity, or hidden fees. Never take money on a promise the product can't keep. Never hold or move other people's money outside a licensed provider.
*Exposure:* criminal, regulatory and civil — deceptive sales acts (Consumer Act, RA 7394 Arts. 50 and 60); false, deceptive or misleading advertising, which includes leaving out material facts (Arts. 110 and 123); extra administrative fines of ₱20,000 to ₱1,000,000 when a deceptive sales act happens online (Internet Transactions Act of 2023, RA 11967 §29(b)); estafa by false pretences, which include falsely claiming qualifications or a business (Revised Penal Code Art. 315(2)(a), as amended by RA 10951); operators of payment systems must register with the Bangko Sentral (RA 11127 §10).

**R8 — Contracts and confidentiality.** Keep FDG's contracts and NDAs: never reuse one client's confidential material for another client or put it in the public repository. Never bind FDG to terms, sign-ups or obligations without the founder (AGENTS.md §6). Respect site and API terms: no automated collection where the terms or a technical measure forbid it.
*Exposure:* civil — obligations arising from contracts have the force of law between the parties (Civil Code Art. 1159); where a technical measure is bypassed, R1 applies as well.

## 4. Check first — regulated or unsettled areas

These are not red lines. Confirm the rule with FLIS before building or launching, and bring in counsel where the escalation triggers of [[13_FDG_Legal_Intelligence_System/00_FLIS_CORE/FLIS-0001 - Charter and Scope|FLIS-0001]] apply.

- **Invoices, receipts and point-of-sale.** Software that issues invoices may need BIR registration or accreditation. The Ease of Paying Taxes Act (RA 11976, 2024) amended the invoicing provisions of the Tax Code (§§113, 237 and 238). This touches the Business Platform's billing and fuel-station work.
- **Payments, e-money and lending.** Use a licensed provider. Operating a payment system requires registration with the Bangko Sentral (RA 11127 §10).
- **Selling online.** An e-retailer's homepage must show its business name, address, phone number and email and, where the service is a regulated profession, its professional-body membership; the same details are filed with the E-Commerce Bureau (RA 11967 §23(f)). Whether a site that only takes enquiries counts is a question for counsel; showing the details is the safe choice either way.
- **Securities and investment offers.** Securities may not be sold or offered for sale or distribution within the Philippines without a registration statement approved by the SEC, unless an exemption applies (RA 8799 §8.1). §9 lists exempt securities and §10 exempt transactions, among them a sale by an issuer to fewer than twenty persons in the Philippines during any twelve-month period (§10.1(k)). Breach carries a fine of ₱50,000 to ₱5,000,000, imprisonment of seven to twenty-one years, or both (§73).
- **Professional practice.** Engineering, architecture and legal services have licensing and sign-off rules (FLIS-0800). For electrical and solar design, follow R6.
- **Environmental and sanitary permits.** [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1500 - FDG Regulatory Compliance Intelligence Module|FRCIM]] owns these.
- **Foreign clients and cross-border data.** Other countries' privacy, consumer and tax laws may apply. This document covers the Philippines only.
- **AI-generated content.** Ownership and licensing of generated text, images and code are unsettled. Record the tool, its terms and the human contribution.
- **Workers and collaborators.** Classification follows the actual legal criteria, not labels ([[13_FDG_Legal_Intelligence_System/07_Employment_and_Collaboration_Law/FLIS-0700 - Employment and Collaboration Law|FLIS-0700]]).
- **Public data collection.** Where a site's terms are silent, keep requests few, honour its robots rules, collect no personal data, and record the terms you checked.
- **Recording features in products.** All-party consent (R2) plus a privacy notice (R3).
- **Public statements about named people or businesses.** True or not, a public statement that a named person, business or facility did wrong, or that its product is defective or unsafe, can be libel (R5). Report privately to the owner or the regulator, or have FLIS check the wording before anything is published.
- **Biometrics, location tracking and employee monitoring.** RA 10173 §3(l) does not name biometrics, but FDG treats biometrics, continuous location data and workplace monitoring as high-risk: a stated purpose, the least intrusive method, a privacy notice, and FLIS-0500 and FLIS-0700 review before building.

## 5. Escalation

1. **In the moment.** Skip only the risky step. Say which line it touches and the lawful alternative, then finish the rest.
2. **Founder decision.** For a check-first item, give the founder the risk in one line and the options. Where a decision is needed, open a [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-TPL-1001 - Legal Risk Record|Legal Risk Record]] with qualitative ratings, as [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1000 - Legal Risk Intelligence|FLIS-1000]] requires — no invented scores.
3. **Counsel.** When FLIS-0001's escalation triggers apply — criminal or regulatory enforcement, high value or liability, a dispute, privilege, uncertain jurisdiction, professional consequence — agents prepare the review package (facts, sources, questions) and the founder's lawyer decides. Agents never give the final opinion.
4. **When something has already crossed a line** — personal data exposed, a false claim published, unlicensed material shipped, a credential leaked: stop, preserve the evidence, don't delete it or rewrite history to hide it, and tell the founder at once. A data exposure follows [[12_FDG_Security_Intelligence_System/11_Incident_Response/FSIS-1102 - Client Data Exposure Containment and Restoration Playbook|FSIS-1102]] and the breach-notification duty in R3. Disputes and claims are recorded under [[13_FDG_Legal_Intelligence_System/11_Disputes_Claims_and_Liability/FLIS-1100 - Disputes Claims and Liability|FLIS-1100]].

## 6. What this document is not

- **Not legal advice, and not a promise that FDG cannot be sued.** Anyone can file a claim; this standard aims to avoid handing anyone a valid one, and it is not a guarantee.
- **Not an authorization.** The ask-first rules of AGENTS.md §6 and the release gates — [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] and [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] to FSIS-0805 — still apply.
- **Not a reason to treat ordinary work as a legal matter.** Most tasks are clear (§2).

## 7. Sources and verification

On 2026-12-20 a read-only fetch checked the cited provisions against the text on lawphil.net, which hosts the text of Philippine laws; the Official Gazette is the official publication. That check could not reach some provisions on the longest pages. On 2026-12-27 the lead read those on the same site, together with RA 10372 and RA 10951, which amended the IP Code and the Revised Penal Code. Apart from §38 of the Data Privacy Act's implementing rules, later amendments, implementing rules, agency issuances and court decisions were not checked. On 2026-12-21 the independent review recorded in FAIS-LCA-0801 §8, and then the lead, re-read RA 10173 §§3(l), 12, 20(f) and 34 and Revised Penal Code Arts. 353, 354 and 361 on the same site.

| Authority | Provisions used | Source | Status |
|---|---|---|---|
| RA 10175 — Cybercrime Prevention Act of 2012 | §4(a)(1)–(5), §4(b)(1)–(3), §4(c)(4), §6 | https://lawphil.net/statutes/repacts/ra2012/ra_10175_2012.html | Verified 2026-12-20 |
| RA 10173 — Data Privacy Act of 2012 | §3(l), §12 (including (f)), §13, §16(b), §20(f), §25, §34; implementing rules §38(a) | https://lawphil.net/statutes/repacts/ra2012/ra_10173_2012.html ; https://privacy.gov.ph/implementing-rules-regulations-data-privacy-act-2012/ | Verified 2026-12-20; §3(l), §12, §20(f) and §34 re-read 2026-12-21; §16(b) and rules §38(a) read 2026-12-27 |
| RA 4200 — Anti-Wiretapping Act | §1, §2 | https://lawphil.net/statutes/repacts/ra1965/ra_4200_1965.html | Verified 2026-12-20 |
| RA 8792 — Electronic Commerce Act of 2000 | §33(a), as modified by RA 10175 §30 | https://lawphil.net/statutes/repacts/ra2000/ra_8792_2000.html | Verified 2026-12-20 |
| RA 8293 — Intellectual Property Code, as amended by RA 10372 | §§155, 168, 170, 172.1, 185.1, 216, 217 | https://lawphil.net/statutes/repacts/ra1997/ra_8293_1997.html ; https://lawphil.net/statutes/repacts/ra2013/ra_10372_2013.html | Read 2026-12-27 |
| Act No. 3815 — Revised Penal Code, as amended by RA 10951 | Arts. 171–172 (falsification), 315(2)(a) (estafa), 353, 354, 355 and 361 (libel) | https://lawphil.net/statutes/acts/act1930/act_3815_1930.html ; https://lawphil.net/statutes/repacts/ra2017/ra_10951_2017.html | Arts. 353, 354 and 361 verified 2026-12-21; Arts. 171–172, 315(2)(a) and 355 read 2026-12-27 |
| RA 7394 — Consumer Act of the Philippines | Arts. 50, 60, 110, 123 | https://lawphil.net/statutes/repacts/ra1992/ra_7394_1992.html | Read 2026-12-27 |
| RA 11967 — Internet Transactions Act of 2023 | §23(f), §29(b) | https://lawphil.net/statutes/repacts/ra2023/ra_11967_2023.html | Title verified 2026-12-20; §§23(f) and 29(b) read 2026-12-27 |
| RA 7920 — New Electrical Engineering Law | §§2(a)(2), 31(a), 31(c), 32(a), 34, 35, 40 | https://lawphil.net/statutes/repacts/ra1995/ra_7920_1995.html | Read 2026-12-27 |
| RA 8495 — Philippine Mechanical Engineering Act of 1998 | §§33(a), 35, 36 | https://lawphil.net/statutes/repacts/ra1998/ra_8495_1998.html | Read 2026-12-27 |
| RA 4566 — Contractors' License Law | §§9(b), 35, used in FLIS-0800 | https://lawphil.net/statutes/repacts/ra1965/ra_4566_1965.html | Read 2026-12-27 |
| RA 11976 — Ease of Paying Taxes Act | amends Tax Code §§113, 237, 238 | https://lawphil.net/statutes/repacts/ra2024/ra_11976_2024.html | Title and amended sections verified 2026-12-20; the amended text was not read |
| RA 11127 — National Payment Systems Act | §10, registration of operators | https://lawphil.net/statutes/repacts/ra2018/ra_11127_2018.html | Verified 2026-12-20 |
| RA 8799 — Securities Regulation Code | §8.1, registration before sale or offer within the Philippines; exemptions in §§9–10; penalties in §73 | https://lawphil.net/statutes/repacts/ra2000/ra_8799_2000.html | §8.1 verified 2026-12-20; §§9, 10.1(k) and 73 read 2026-12-27 |
| RA 386 — Civil Code | Art. 1159 | https://lawphil.net/statutes/repacts/ra1949/ra_386_1949.html | Read 2026-12-27 |

## 8. Change control and review triggers

- **Owner:** the founder. FLIS maintains this document under [[13_FDG_Legal_Intelligence_System/01_Legal_Governance/FLIS-0100 - Legal Governance|FLIS-0100]]; it stays a Draft until counsel reviews the red-line list.
- **Review** when a cited law changes ([[13_FDG_Legal_Intelligence_System/13_Regulatory_Change_Intelligence/FLIS-1300 - Regulatory Change Intelligence|FLIS-1300]]), when FDG enters a new jurisdiction or a regulated activity, after an incident or a near miss, and when counsel reviews it.
- **Re-verify** every citation against the current official text before any legal determination or client-facing use.
- **Change a red line** only by a dated amendment that records the founder's decision.
- **Audit records:** the first legal-line sweep of all FDG intelligence is [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|FAIS-LCA-0801]]; the review of named-company studies and project claims is [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
- **v1.1 (2026-12-21), after the independent review recorded in FAIS-LCA-0801 §8.** R5 now says that truth alone is not a defence against libel, and public damaging statements about named people, businesses or facilities become check-first (§4). R3's marketing rule now matches FLIS-0900 and RA 10173 §12(f): a recorded lawful basis, either consent or a legitimate-interests assessment FLIS has accepted, instead of consent only. R3 also states the §20(f) conditions for breach notification and allows real test data only in an access-controlled environment. The §2 lawful-basis list, the R1 exposure, the §4 securities item and the §6 wording are more precise; §4 gains items for public statements and for biometrics, location and monitoring; §7 records the provisions re-read. The R5 and R3 changes alter red lines: they were applied under the founder's directive of 2026-12-20 to enhance what the sweep found, and the founder can reverse either by a dated amendment.
- **v1.2 (2026-12-27), citations and exposure only; no red line changed.** Section and article numbers replace every "not re-verified" flag, after the provisions were read (§7). R6's exposure adds the electrical-engineering law, which also governs solar design, and the rule on sealed mechanical plans and quotations. §4 gains an item on selling online.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[13_FDG_Legal_Intelligence_System/README|README]] → [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1000 - Legal Risk Intelligence|FLIS-1000]] → this document
