# GS-POM-005-A — Contractor Pre-Punchlist Self-Inspection Procedure (Rev 0)

Grand Summit Hotel · sub-procedure of GS-POM-005 Construction and Turnover · MRR [GS-WS01-CON-013](../../02_Baseline-and-Gaps/Master_Readiness_Register.csv) · **Status: Proposal, issued for Main Contractor acknowledgement. Dates to follow.**

## 1. Purpose

The hotel team will run the **initial punchlist inspection** only on areas the contractor has already finished, cleaned, tested and inspected themselves. This procedure tells the construction team exactly what they must check, record and submit **before** they ask for that inspection.

It stops three problems:

- the hotel walks areas that are still under construction, and raises hundreds of items the contractor already knew about;
- concealed services, leak tests and life-safety tests are not proven, then fail later behind finished ceilings and tiles;
- the punch list becomes too long to manage and the opening package slips.

## 2. Scope

Every room, area and system space in Grand Summit that is to be handed to the hotel. Applies to the Main Contractor and every subcontractor (civil/architectural, MEPF, fire protection, ELV/IT, vertical transport, kitchen and laundry equipment, FF&E installation where in contract scope).

The room and area list comes from the approved room inventory and floor plans (still awaited, [IG-002](../../02_Baseline-and-Gaps/Information_Gap_Register.csv)). Until it is received, areas are registered one by one in the [Construction and Turnover Register](../Construction_Turnover_Register.csv) as `GS-AREA-<code>` when the contractor first requests an inspection.

## 3. Roles

| Role | Responsibility in this procedure |
|---|---|
| Main Contractor Project Manager | Owns the request; confirms the area is complete and safe to enter |
| Contractor QA/QC Engineer | Performs and signs the self-inspection; keeps the evidence |
| Trade supervisors / subcontractors | Close their own snags; supply their test records |
| Project Management / Construction (owner's side) | Receives the request; checks entry criteria; schedules the inspection |
| Chief Engineer / Engineering | Joins inspections for MEPF, life safety and plant; verifies MEPF punch items closed |
| Rooms Division / Housekeeping | Joins guestroom and public-area inspections |
| Security / Fire Safety Officer | Joins life-safety and escape-route checks |
| Master Readiness Coordinator | Keeps the logs; reports to management |

Names are not yet assigned (IG-020, IG-021). Until they are, the role title is the owner.

## 4. The five steps

```
1 SELF-INSPECT  →  2 CERTIFY  →  3 REQUEST (RFPI)  →  4 ENTRY CHECK  →  5 INITIAL PUNCHLIST INSPECTION
   contractor        contractor      contractor          owner's side         joint team
                                                         (accept / return)
```

### Step 1 — Self-inspect (contractor)

1. Use the [Pre-Punchlist Checklist Library](Pre_Punchlist_Checklist_Library.csv) (203 checks, also as printable sheets in the [Excel kit](Grand_Summit_Pre_Punchlist_Kit.xlsx)).
2. Apply **GEN (all areas)** to every area, then the area-type checklist(s) that fit: `GRM` guestroom, `GRB` guestroom bathroom, `COR` corridor/lift lobby, `STR` stairs and escape routes, `PUB` public areas, `TOI` toilets, `KIT` kitchens, `BOH` back-of-house, `MPR` mechanical plant, `HPR` heat pump room (hot-water generation only, distribution excluded), `ELR` electrical rooms, `FPR` fire pump room, `ROF` roof and facade, `LFT` elevators, `EXT` external.
3. Mark every line **Pass**, **Fail** or **N/A**. N/A needs a one-line reason. A blank line is a Fail.
4. Fix what fails and re-check. Keep the contractor's own snag list until it is closed.
5. Take evidence as listed against each check: photos with the area code in the file name, signed test records, certificates.

### Step 2 — Certify (contractor)

Complete one [Self-Inspection Certificate](Self_Inspection_Certificate.md) per area (or per floor for corridors/stairs, per system space for plant rooms), and record it in the [Self-Inspection Log](Self_Inspection_Log.csv) as `SIR-nnn`. The Contractor QA/QC Engineer and Project Manager both sign.

### Step 3 — Request the initial punchlist inspection (contractor)

Submit a [Request for Initial Punchlist Inspection (RFPI)](Request_for_Initial_Punchlist_Inspection.md) with:

- the signed self-inspection certificate(s);
- the completed checklist sheets;
- the documents in the [Document Submission Checklist](Document_Submission_Checklist.md).

Group requests sensibly: a full floor of guestrooms, or one plant room, not one room at a time unless agreed.

### Step 4 — Entry check (owner's side, before any inspection is scheduled)

Project Management / Construction, with Engineering for MEPF areas, reviews the request against the **entry criteria** (section 5). Result is recorded in the [RFPI Log](RFPI_Log.csv):

- **Accepted for Inspection**: every entry criterion met. The inspection is scheduled.
- **Returned – Entry Criteria Not Met**: the reason is written on the RFPI. The contractor fixes and re-submits under a new RFPI number. Nobody walks the area.

### Step 5 — Initial punchlist inspection (joint)

The joint team walks the area with the contractor. Every item found goes into the [Punchlist Log](Punchlist_Log.csv) as `PL-nnnn` with location, discipline, category, photo and responsible trade. The RFPI becomes **Inspected**, and **Closed** when every punch item from it is Verified Closed or formally deferred.

## 5. Entry criteria — all must be true before an inspection is accepted

| # | Entry criterion | How it is proven |
|---|---|---|
| E1 | The area is registered in the Construction and Turnover Register | `GS-AREA-<code>` row exists |
| E2 | Self-inspection done against GEN plus every applicable area-type checklist, current revision | Signed SIR in the log, checklist sheets attached |
| E3 | **Zero failed checks** and **zero open hold points** on the self-inspection | SIR counts: fail = 0, open hold points = 0 |
| E4 | Concealed works were inspected and ceilings released before closure | Signed concealed-works and ceiling release records (GEN-002, GEN-003) |
| E5 | Wet areas passed waterproofing flood tests and supply pipework passed pressure tests | Test records (GRB-001, GRB-002, TOI-003, ROF-001) |
| E6 | Life-safety devices in the area are installed and tested to the fire alarm panel; escape routes clear; emergency lighting tested | FLS test records |
| E7 | Permanent power on; systems serving the area have completed individual tests | Energisation and test records |
| E8 | Builder's clean done, temporary works removed, area safe to enter | Photos; access confirmation on RFPI |
| E9 | Contractor's internal snag list closed, or every remaining item listed on the RFPI | Snag list attached |
| E10 | Documents in the Document Submission Checklist attached | Checklist ticked, docs_complete = Yes |

**Hold points** are checks marked `hold_point = Yes` in the library (113 of 203). They cover life safety, concealed works, leak and pressure tests, energisation, plant start-up and statutory certificates. One open hold point means the request is returned.

## 6. Punch item categories (proposal, awaiting decision [MD-013](../../00_Project-Control/Management_Decision_Log.csv))

| Category | Meaning | Examples | Can it be deferred past area release? |
|---|---|---|---|
| **A – Safety/Critical** | Life safety, statutory, water ingress, electrical safety, or prevents the area from being used | Fire door not latching, missing fire-stopping, leak, failed RCD, emergency light not working | **No.** Must be Verified Closed before release |
| **B – Functional** | Something does not work as designed but is not a safety risk | FCU noisy, lock not reading card, drain slow, light not on switch | Only with written deferral by the release authority under the residual-defect process (MD-009) |
| **C – Cosmetic/Finishing** | Appearance and finish | Paint touch-up, scratch, silicone untidy, grout stain | Yes, under MD-009, with owner and target date |

Category values, the deferral rule and who may approve a deferral are proposals until management decides MD-013 and MD-009.

## 7. Closing punch items

1. Contractor rectifies and records `rectified_by`, `rectified_date` and an after photo. Status: **Rectified – Awaiting Verification**.
2. The hotel's inspector (Engineering for MEPF/FLS, Rooms for finishes) re-checks. **Verified Closed** needs `verified_by`, `verified_date` and the after photo. The verifier cannot be the person who rectified.
3. Not fixed: **Rejected – Reopened**, back to the contractor.
4. Disagreement on whether it is a defect: **Disputed**, escalated to the Construction–Engineering coordination meeting; it stays open meanwhile.
5. Deferral: **Deferred – Approved** only for categories B/C, with deferral authority and reference. Deferred items transfer to the [Post-Opening Deficiency Register](../../09_Phased-Opening-and-Handover/Post_Opening_Deficiency_Register.csv) at handover.

The checker (`por_tool.py validate`) enforces steps 2, 5 and the entry criteria E2, E3 and E10.

## 8. What this procedure does not do

- It does not set acceptance values. Tolerances, temperatures, pressures, light levels and noise limits come from the approved drawings, specification, test procedures and authority requirements (still awaited, IG-010, IG-016). Each check names where its criterion must come from.
- It does not replace testing and commissioning (GS-POM-004), statutory inspections, or the guestroom acceptance (GS-POM-006). A clean initial punchlist is one input to area turnover, not acceptance.
- It does not set dates. Inspection windows will be added to the Integrated Master Timeline once the construction schedule is received (IG-006).

## 9. Records

| Record | File | ID |
|---|---|---|
| Checklist library | [Pre_Punchlist_Checklist_Library.csv](Pre_Punchlist_Checklist_Library.csv) | `PPC-<area>-nnn` |
| Self-inspection log | [Self_Inspection_Log.csv](Self_Inspection_Log.csv) | `SIR-nnn` |
| Request log | [RFPI_Log.csv](RFPI_Log.csv) | `RFPI-nnn` |
| Punch list | [Punchlist_Log.csv](Punchlist_Log.csv) | `PL-nnnn` |
| Typical guestroom checklist (one per room) | [Samples/](Samples/Guestroom_Typical_Checklist.md) | GEN + GRM + GRB |
| Heat pump room checklist + sample punchlist | [Samples/](Samples/Heat_Pump_Room_Checklist_and_Sample_Punchlist.md) | illustrative only |
| Pre-opening dashboard + phone/tablet inspection app (offline, one file, results saved on the device) | [App/Grand_Summit_Pre_Punchlist_App.html](App/Grand_Summit_Pre_Punchlist_App.html) | generated preview |
| Backup and Google Sheets sync guide | [App/Backup_and_Google_Sheets_Sync_Guide.md](App/Backup_and_Google_Sheets_Sync_Guide.md) | device copies · file · .xlsx · Google |
| Printable kit | [Grand_Summit_Pre_Punchlist_Kit.xlsx](Grand_Summit_Pre_Punchlist_Kit.xlsx) | generated, do not edit as master |

Contractor acknowledgement: ____________________ (Main Contractor PM)   Date: ______
