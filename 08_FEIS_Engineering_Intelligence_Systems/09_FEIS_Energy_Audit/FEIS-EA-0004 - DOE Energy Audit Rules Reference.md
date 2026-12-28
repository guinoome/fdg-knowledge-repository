---
id: FEIS-EA-0004
title: DOE Energy Audit Rules Reference
status: REFERENCE - read 2026-12-28; not legal advice; re-check before every audit
owner: FEIS
parent: FEIS-EA-0000
created: 2026-12-28
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: "done 2026-12-28, same-provider fresh reviewer; findings fixed"
engineer_review: pending
tags: [feis, energy-audit, doe, compliance]
---

# DOE energy audit rules reference

What the Philippine Department of Energy (DOE) circulars say about energy audits of commercial buildings, in plain words. This is a working reference for the app design. **It is not legal advice.** FLIS owns the official requirement records ([[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1508 - Philippine Regulatory Source Register|FLIS-RCIM-1508]]); these rows wait to be taken over there.

## 1. What was read

| Source | Read | About |
|---|---|---|
| [DC2023-12-0036](https://doe.gov.ph/circular-no-dc-2023-12-0036) | All 12 pages | Commercial establishments: types, reports, audits |
| [DC2024-05-0011](https://doe.gov.ph/circular-no-dc-2024-05-0011) | All pages | Inspections and penalties |
| [DC2024-08-0024](https://doe.gov.ph/circular-no-dc-2024-08-0024) | All 6 pages | Minimum energy performance |
| [DC2022-04-0013](https://lpr.adb.org/resource/adoption-certification-guidelines-energy-audit-conducted-firm-partnership-corporation-and) | Rules and most annexes (A to F); G to I not read | Certifying firms that do audits |
| DC2021-05-0011 | Parts: evaluation criteria and Annexes A and B | Tax-incentive endorsement of projects |
| [DC2026-10-0022](https://doe.gov.ph/circular-no-dc-2026-10-0022) | First 2 pages | Certifying energy officers and managers |
| [DOE advisory for 2023](https://energyauditorph.com/advisory-cy-2023-obligations-of-designated-establishments-in-the-commercial-industrial-and-transport-sectors/) | Main parts, copy on another site | Validation certificate, inspection timing |
| [DOE news, 17 April 2026](https://doe.gov.ph/news/press-releases/3413692--doe-extends-cy2025-energy-compliance-deadline-amid-national-energy-emergency) | Read | Deadline for the 2025 reports, portal address |

**Not seen:** the portal guidelines of January 2025 and any official audit report form. None of the circulars read gives a required table of contents for the audit report.

## 2. Which type is the building?

Commercial sector, using the **previous calendar year** (DC2023-12-0036, sections 8 and 11):

| Total electricity and fuel, kWh-equivalent | Type |
|---|---|
| 50,000 and below | Other (reporting encouraged, not required) |
| 50,001 to 500,000 | Type 1 |
| 500,001 to 4,000,000 | Type 2 |
| 4,000,001 and above | Type 3 |

- The total covers 1 January to 31 December, fuel included. Fuel is converted with the DOE's **latest published** factors.
- The type can change every year. If it changes, the higher duty applies (section 9).
- Industrial sites have different limits (DC2023-12-0037, not read in the original).
- Older reports and web pages still show limits from the 2020 circular, which this one repealed (section 27). The app must never use those.

## 3. Which audit, and how often?

DC2023-12-0036, section 17:

| Type | Audit | Who may do it |
|---|---|---|
| Type 1 | Level 1: walk-through, centred on the big energy uses | An in-house certified auditor is accepted, subject to DOE evaluation |
| Types 2 and 3 | Level 2. An establishment that already filed a Level 1 files one more Level 1, then Level 2 | An in-house certified auditor's work needs validation by a DOE registered or certified ESCO, auditor or firm |

- First compliance year, then every **three years**. The highest type reached in those three years sets the level of the next audit.
- Establishments may audit each other. The certification or project agreement must be attached to a cross-audited or validated report.
- The advisory for 2023 says the validation certificate shows the date, the auditor's name, signature and certification number, and a recommendation that the report can be submitted.
- The audit must be done by a certified auditor (DC2022-04-0013, section 4).

## 4. Reports and dates

| Report | When |
|---|---|
| Annual Energy Efficiency and Conservation Report | Every 15 April (section 26) |
| Annual Energy Utilization Report | Every 15 April |
| Energy Audit Report | Once every three years. Section 26 ties it to the same 15 April date; confirm for the year it is due |

- Filing counts only through the DOE online portal (section 15). The April 2026 news gives its address as `de.eumb.ph` and says other submissions are not valid.
- The 2025 reports were extended to 15 May 2026. **Do not assume the next year gets the same extension.**
- Each establishment also names its big energy uses (section 10), has an energy management policy in line with ISO 50001 or similar (section 16), and has a Certified Energy Manager; an energy conservation officer is support staff (section 13). The penalty table in DC2024-05-0011 says officer **or** manager.

## 5. Energy index

DC2023-12-0036 gives two indices (sections 3 and 12). EUI is yearly energy divided by gross floor area. The Building Energy Index is:

**BEI = (TBEC − NAC − DCEC) ÷ [(GFA − CPA − DCA) − (GLA × FVR)] × AWH ÷ WOH**

| Term | Meaning |
|---|---|
| TBEC | Total building energy use, kWh a year |
| NAC | Energy of areas without air conditioning, such as parking and storage |
| DCEC, DCA | Data centre energy and area |
| GFA, CPA, GLA | Gross floor, car park and leasable area |
| FVR | Floor vacancy rate |
| AWH, WOH | Average and weighted weekly operating hours |

The circular describes the area basis of BEI in two ways: section 3 speaks of occupied or net floor area, and section 12 of gross floor area. **Ask the DOE which applies.** Required performance levels by sector were still to be issued when DC2024-08-0024 was signed (August 2024); none was found in this reading. The app must not say a building passes or fails one.

## 6. Inspections

DC2024-05-0011: written notice five days before (the rule says working days, its annex says calendar days). The team checks the annual reports, the audit report, the energy management system and the big energy uses. Results come within 20 working days.

**Papers to have ready:** electricity and fuel bills, the energy management policy or manual, the audit report, and proof of reported projects. The app can print this folder.

## 7. Penalties

Three schedules were found, so ask a lawyer before quoting any amount:

| Case | DC2023-12-0036 (December 2023) | DC2024-05-0011 (May 2024) |
|---|---|---|
| Not filing: 1st, 2nd, 3rd time. The 2023 rule names the two annual reports; the 2024 rule says any required report | ₱100,000; ₱500,000; ₱1,000,000 | ₱10,000; ₱100,000 to ₱500,000; ₱1,000,000 |
| False or altered filing | ₱100,000; ₱500,000; ₱1,000,000 | ₱100,000 to ₱500,000, then ₱1,000,000 |

DC2024-08-0024, section 12, has its own schedule for the performance rules: ₱100,000, ₱500,000 and ₱1,000,000 for not meeting them, and ₱500,000 then ₱1,000,000 for false filing. DC2024-05-0011, section 9, repeals earlier rules that conflict with it; what that changes is for the lawyer.

The highest level adds endorsement to the local government. This is why the app blocks a report whose numbers disagree, and never fills a gap by itself.

## 8. What this means for the design

| Rule | In the app |
|---|---|
| Type comes from the yearly total | Worked out, never typed (check C13) |
| Limits and factors change | Kept as dated tables with their source |
| Validation may be needed | A reviewer role and certificate fields |
| Portal only | A checklist and data sheet; a person files and attaches the receipt |
| Calibration year asked of certified firms (DC2022-04-0013, Annex E) | Instrument list with dates |
| Records may be inspected | Every number opens its source; an inspection folder can be printed |
| Project endorsement for tax incentives (DC2021-05-0011) needs an audit report signed by a registered or certified auditor, at least 15% saving and ₱10 million project cost | A savings measure can be marked "may qualify, check current rules" |

## 9. Re-check before each audit

- [ ] Newest circulars and advisories on the DOE site
- [ ] Portal address, forms and file limits
- [ ] Deadline for the year
- [ ] Fuel conversion factors
- [ ] The auditor's certificate is still valid
- [ ] Any required performance level for this kind of building
