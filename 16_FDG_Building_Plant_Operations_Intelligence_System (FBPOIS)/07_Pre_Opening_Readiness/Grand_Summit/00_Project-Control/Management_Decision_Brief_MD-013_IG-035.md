# Grand Summit — Management Decision Brief: MD-013 and IG-035 (2026-12-01)

**For:** General Manager / Corporate Management (decision authority per IG-021, still to be confirmed) · **Prepared by:** pre-opening readiness team · **Status: for decision, nothing decided yet**

Two items need management before the contractor pre-punchlist can be issued and used on site:

| Item | What is needed from management | Why now |
|---|---|---|
| **MD-013** | A decision: adopt the pre-punchlist entry criteria and the A/B/C punch categories | Without it the contractor can request inspections on unfinished areas, and residual defects have no agreed severity |
| **IG-035** | A direction: instruct Project Management / MEPF contractor to supply the heat pump records (REQ-053) and confirm the plant scope boundary | The heat pump room checklist (HPR) cannot be applied to the real plant until the arrangement is known; the brief lists boilers/calorifiers only |

---

## 1. MD-013 — Adopt the pre-punchlist entry criteria and punch categories

**Recommendation: adopt as written in [GS-POM-005-A](../03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Procedure.md) §5–6, with the interim rule in 1.3.**

### 1.1 What is being adopted

**Entry criteria E1–E10.** The hotel team schedules an initial punchlist inspection only when all of these are true for the area. Otherwise the request is returned and nobody walks the area.

| # | The area must have… |
|---|---|
| E1 | a `GS-AREA-` row in the Construction and Turnover Register |
| E2 | a signed self-inspection against GEN plus every applicable area checklist |
| E3 | zero failed checks and zero open hold points on that self-inspection |
| E4 | concealed works inspected and ceilings released before closure |
| E5 | wet-area flood tests and supply pipework pressure tests passed |
| E6 | life-safety devices tested to the fire alarm panel, escape routes clear, emergency lighting tested |
| E7 | permanent power on and individual tests done for the systems serving it |
| E8 | builder's clean done, temporary works removed, safe to enter |
| E9 | the contractor's own snag list closed, or every open item listed on the request |
| E10 | the documents in the Document Submission Checklist attached |

**Punch categories and deferral:**

| Category | Meaning | May it stay open after the area is released? |
|---|---|---|
| A – Safety/Critical | life safety, statutory, water ingress, electrical safety, or the area cannot be used | **Never.** Verified Closed before release |
| B – Functional | does not work as designed, no safety risk | Only with written deferral by the release authority under the residual-defect process (MD-009) |
| C – Cosmetic/Finishing | appearance and finish | Yes, under MD-009, with an owner and a target date |

### 1.2 Options

| Option | Effect |
|---|---|
| **Adopt (recommended)** | The kit is issued to the Main Contractor for acknowledgement. The app and checker already enforce E2, E3 and E10, never allow category A to be deferred, and allow no deferral at all until MD-009 is decided (1.3) |
| Adopt with changes | State the change below. The procedure, checklist library and checker are updated to match before issue |
| Not adopt / defer | The contractor may request inspections on any area; the punch list will mix unfinished work with genuine defects; GS-WS01-CON-013 stays Not Started |

### 1.3 Interim rule until MD-007 and MD-009 are decided

The deferral rule for B and C points to the residual-defect process (MD-009) and the release authority (MD-007). Neither is decided yet. **Until they are, no punch item of any category can be deferred.** Every item stays open until it is Verified Closed. The tools enforce this:
- **Checker:** it rejects any `Deferred – Approved` item while the Decision Log does not show MD-009 decided, with the decision and who made it recorded. It also rejects every deferral of category A.
- **App:** it shows no Defer button until then. It says "No deferral until management decides MD-009" instead.

This follows from GS-POM-005-A §6, which allows a deferral only under the residual-defect process. It is the cautious default, and it needs no extra decision. It is stated here so nobody is surprised by it.

### 1.4 Also asked of the same meeting (linked, not required for MD-013)

- **MD-009:** the residual-defect acceptance process, i.e. who may accept a deferred B/C item and how it moves to the Post-Opening Deficiency Register.
- **MD-007:** the delegated authority for each phased release.
- **MD-010:** the escalation route for disputed punch items (the procedure sends them to the Construction–Engineering coordination meeting meanwhile).

### 1.5 Decision record — MD-013

| | |
|---|---|
| Decision | ☐ Adopted as written ☐ Adopted with changes ☐ Not adopted ☐ Deferred to: ________ |
| Changes (if any) | |
| Decided by (name, role) | |
| Date | |
| Signature | |

After signature: record it in the [Management Decision Log](Management_Decision_Log.csv) (status, decision, decided_by, decision_date), mark GS-POM-005-A §6 as approved, and issue the kit to the Main Contractor for acknowledgement.

---

## 2. IG-035 — Heat pump room arrangement and plant boundary

### 2.1 What management is asked to do

1. **Direct** Project Management / Construction to obtain from the MEPF contractor the records listed in 2.2 (request REQ-053), and **set the date** they are due. No date has been proposed: the construction schedule (IG-006) is not yet available to derive one.
2. **Confirm the owners:** request owner Project Management / Construction; technical clarification by the Chief Engineer, as recorded in the gap register.
3. **Confirm the proposed scope boundary** for the heat pump room checklist (HPR), or name the person who will. The boundary sits at the **hot-water outlet isolation valve** of the generation plant. Heat pumps, the refrigerant circuit, the primary loop, primary pumps, tanks, controls, power and the room fall inside HPR. Risers, floor branches and return circulation are outside it: they are inspected under GS-WS03-MEP-003/005 and GS-WS04-TNC-008, and the hot-water concern IG-011 covers them. The exact valve is identified once the approved schematic arrives.

### 2.2 Information request to the MEPF contractor (REQ-053 / IG-035) — ready to send

> **Subject:** Grand Summit — heat pump plant records needed for the pre-punchlist inspection (REQ-053)
>
> Please provide the **approved revision** of the following for the hot-water generation plant serving Grand Summit:
>
> 1. Heat pump schedule: number of units, make and model, type (air-source / water-source; EVI or high-temperature where applicable), heating capacity, power supply.
> 2. Refrigerant: type and charge per unit, and the refrigerant leak detection and ventilation arrangement for the room.
> 3. Storage and buffer tanks: number, volume, design pressure and temperature, relief valve settings.
> 4. Primary pumps: number, duty/standby arrangement, controls.
> 5. Backup or top-up heating (if any): type and control sequence. Confirm whether heat pumps replace or supplement the boilers/calorifiers named in the project brief.
> 6. Hot-water generation schematic and heat pump room layout, showing the **outlet isolation valve** where the generation plant ends and distribution begins, with its tag.
> 7. Control and BMS points list for the plant, and the operating setpoints (including any thermal disinfection cycle).
> 8. Manufacturer installation and operation manuals for the installed model, and the commissioning/start-up procedure.
>
> These records let the hotel team apply the heat pump room checklist to the installed plant, and set the boundary between this inspection and the hot-water distribution inspection.

### 2.3 Direction record — IG-035 / REQ-053

| | |
|---|---|
| Request sent to (company, role) | |
| Due date set by management | |
| Boundary at outlet isolation valve | ☐ Confirmed ☐ Changed: ________ ☐ To be confirmed by: ________ |
| Directed by (name, role) | |
| Date | |

After sending: set REQ-053 to *Requested* with date_requested, and IG-035 to *Requested*, in the registers. When the records arrive, log them as SRC rows, map the HPR checks to the real tags, and close IG-035 with the evidence reference.

---

*Nothing in this brief sets a date, capacity or rating. Every proposal above stays a proposal until it is signed. Source documents: [GS-POM-005-A](../03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Procedure.md), [heat pump room checklist](../03_Construction-and-Turnover/Pre-Punchlist/Samples/Heat_Pump_Room_Checklist_and_Sample_Punchlist.md), [Information Gap Register](../02_Baseline-and-Gaps/Information_Gap_Register.csv), [Information Request List](../01_Source-Documents/Information_Request_List.csv).*
