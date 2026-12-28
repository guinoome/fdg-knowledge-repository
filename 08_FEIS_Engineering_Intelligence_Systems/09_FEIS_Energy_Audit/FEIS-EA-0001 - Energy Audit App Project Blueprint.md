---
id: FEIS-EA-0001
title: FEIS Energy Audit App - Project Blueprint
status: PROPOSED - for founder correction; no app code has been written
owner: FEIS
parent: FEIS-EA-0000
created: 2026-12-28
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: "done 2026-12-28, same-provider fresh reviewer; findings fixed"
engineer_review: pending
tags: [feis, energy-audit, blueprint, offline, field-app]
---

# FEIS Energy Audit app: project blueprint

> **In one line:** technical staff record the building on a phone, with or without signal; the auditor checks, calculates and writes the report from the office, using the same records.

This is the plan only. Nothing has been built. Building waits for the founder's start, because the software freeze and "plumbing app first" (kept on 2026-12-27) still stand.

![Sample screens: the technician's phone and the auditor's desk](assets/FEIS-EA-0001-sample-screens.png)

*Sample screens with made-up data, drawn for correction. They are not the app.*

| Read next | For |
|---|---|
| [[08_FEIS_Engineering_Intelligence_Systems/09_FEIS_Energy_Audit/FEIS-EA-0002 - Field Data Forms and Equipment Catalogue\|FEIS-EA-0002]] | What the technician records for each kind of equipment |
| [[08_FEIS_Engineering_Intelligence_Systems/09_FEIS_Energy_Audit/FEIS-EA-0003 - Calculation Rules, Checks and Test Answers\|FEIS-EA-0003]] | Every formula, every automatic check and the answers they must give |
| [[08_FEIS_Engineering_Intelligence_Systems/09_FEIS_Energy_Audit/FEIS-EA-0004 - DOE Energy Audit Rules Reference\|FEIS-EA-0004]] | What the DOE requires, with sources |
| [[08_FEIS_Engineering_Intelligence_Systems/09_FEIS_Energy_Audit/FEIS-EA-0005 - Audit Report Template and Data Map\|FEIS-EA-0005]] | The report, chapter by chapter, and where each number comes from |
| [[08_FEIS_Engineering_Intelligence_Systems/09_FEIS_Energy_Audit/FEIS-EA-0006 - Master Build Prompt\|FEIS-EA-0006]] | The prompt to give the builder after approval |

## 1. What it is for

An energy audit report is slow because the same number is written many times: on paper, in a spreadsheet, in a table and again in the text. Each copy can go wrong. This app records a number once, at the machine, with proof. Every table, chart and sentence reads that one record.

**It succeeds when:**

- the auditor can finish the analysis without going to the site, or knows exactly which reading is missing;
- every figure in the report opens to the reading, photo or bill behind it;
- no report can be issued while its tables disagree with each other;
- a technician can work a whole day in a basement with no signal and lose nothing.

**It must never:** invent or silently fill a missing reading, sign for anyone, submit to the DOE by itself, or call a building "compliant".

**Not in the first version:** live meters and building-automation links, ISO 50001 management, industrial and transport sectors, 3D building views, iPhone, and automatic filing of the DOE annual reports.

## 2. Who uses it

| Person | Works on | Does | Cannot do |
|---|---|---|---|
| **Technical staff** | Android phone or tablet | Lists equipment, takes readings and photos, answers re-check requests | Change a reading after the auditor accepts it; see costs or other clients |
| **Auditor** (DOE-certified) | Office computer | Plans the audit, accepts or returns readings, sets assumptions, analyses, writes and signs the report | Edit a technician's reading; they return it or record a correction with a reason |
| **Reviewer** (validating auditor, ESCO or certified firm, when the DOE rule needs one) | Office computer | Reads everything, comments, records the validation certificate details | Change data |
| **Client contact** | Web link | Uploads bills, drawings, schedules and occupancy; reads the issued report | See drafts, other clients, or internal comments |
| **Office admin** | Office computer | Adds people, instruments and projects | Accept readings or sign |

One person may hold two roles in a small firm. The record still shows which role they acted in. The person who took a reading cannot be the one who accepts it, unless the auditor records why.

## 3. How the two sides link

```mermaid
flowchart LR
  A[Auditor sets up audit and scope] --> B[App builds a site list]
  B --> C[Technician downloads it before leaving]
  C --> D[Records equipment, readings, photos. Offline is fine]
  D --> E[Sends when signal returns]
  E --> F{Auditor checks}
  F -- Accept --> G[Calculations]
  F -- Return with reason --> D
  H[Client uploads bills and drawings] --> G
  G --> I{All report checks pass?}
  I -- No --> F
  I -- Yes --> J[Draft report]
  J --> K[Auditor signs outside the app or on the PDF]
  K --> L[Client files it in the DOE portal]
```

### The life of one reading

`Not taken` → `Saved on phone` → `Sent` → `Accepted` or `Returned` → (if returned) a new reading that points back to the old one.

Readings are never overwritten. A re-measurement is a second record, so the history stays.

### What makes going to the site optional

The auditor can judge a reading only if the evidence is strong enough. For each machine the phone therefore collects:

1. a photo of the nameplate and one of the meter display showing the reading;
2. where it is, by area and by electrical panel;
3. what the machine was doing at that moment (running, cycling, standby) and its speed or load if shown;
4. which instrument was used, with its calibration date;
5. running hours and **how they are known**: hour meter, building system, logbook, interview or assumption.

If the machine cannot be reached, the technician chooses a reason. "Not measured: locked room" is a valid answer. A blank is not.

**A limit to state plainly:** this reduces site visits; it does not replace professional judgement. The certified auditor decides whether a visit is needed, and the report records whether they went.

## 4. The audit from start to finish

This is the usual order of an energy audit, reorganised so that each step has an owner and an exit check.

| Stage | Main work | Owner | May move on when |
|---|---|---|---|
| 1. Set up | Building, scope, audit level, DOE type, people, instruments | Auditor | A **provisional** type is set, and past audits (level, date) are recorded |
| 2. Papers | 12 to 36 months of bills, fuel receipts, drawings, equipment list, occupancy, schedules | Client, auditor | The complete previous calendar year, January to December, for every energy source. The **final** type and audit level are then worked out, not typed in |
| 3. Site list | Areas, panels and expected equipment; sample plan for repeated items | Auditor | The technician has it on the phone |
| 4. Walk-through and readings | Equipment, power, temperature, humidity, light, building envelope | Technical staff | Every item is read or has a reason |
| 5. Check | Accept or return | Auditor | Nothing is waiting |
| 6. Balance | Add up use by system and compare with the bills | Auditor | The gap is within the limit or explained |
| 7. Analyse | Big energy users, indices, weather or occupancy link, what is already done | Auditor | All assumptions have a source |
| 8. Savings measures | Saving, cost, payback, risk, priority | Auditor | Every measure has all five |
| 9. Report | Fill the template, read, correct | Auditor, reviewer | All report checks pass |
| 10. Sign and file | Signature, validation if needed, DOE portal | Auditor, client | The portal receipt is attached |

## 5. Screens

**Technician (phone).** Large buttons, one hand, readable in sunlight, usable with gloves.

1. *Today*: my site lists, how much is done, how many records are waiting to send.
2. *Area*: the machines here. Green is done, amber needs a look, grey is not started.
3. *Machine*: scan the tag or pick from the list, photograph the nameplate, enter its values.
4. *Reading*: only the boxes that machine needs. Power is worked out as they type, and an odd value gets a question straight away, while they are still standing there.
5. *Re-check*: what the auditor returned, and why.
6. *Send*: what is on the phone, what has arrived, what failed, and a "send again" button.

**Auditor (computer).**

1. *Audits*: every project with its stage and what is blocking it.
2. *Check readings*: photo on the left, values on the right, history below. Keys for accept and return.
3. *Bills*: a 12-month grid per energy source, with the bill beside it.
4. *Balance*: use by system against the bill, with the unexplained part always shown.
5. *Big users and indices*: ranking, kWh per square metre, load factor.
6. *Savings measures*: saving, cost, payback, priority, and how sure we are.
7. *Report*: the draft on one side, failed checks on the other. Clicking a number opens its source.

**Time targets, to be tested on site:** a typical motor in 90 seconds; a repeated item such as a room fan-coil unit in 30 seconds.

## 6. Working without signal

| Rule | How |
|---|---|
| The phone is complete by itself | The site list, forms, drawings and instrument list are downloaded first. The app shows **Ready for offline** only after it has checked they are all there |
| Save first, send later | Each entry is saved on the phone before the screen says "Saved". Sending happens in the background |
| Never twice, never lost | Every record gets its own ID on the phone. Sending the same record again changes nothing on the server. The phone deletes its copy only after the server confirms the record and the photo match |
| Two people, one machine | Readings are added, never overwritten, so both are kept and the auditor picks. If both edit the same machine's *details*, the app shows both versions and asks |
| Photos are heavy | Readings go first and photos follow, on Wi-Fi only if chosen. A reading without its photo yet is marked "photo on the way" and cannot be accepted |
| Lost phone | The data on the phone is encrypted and needs a PIN or fingerprint. The office can end that phone's access; work not yet sent is lost, so the app warns when records are more than 24 hours old |
| Wrong phone clock | The app keeps the phone's time and the server's time, and flags a large gap |
| Rules change mid-audit | The site list keeps the form and rule version it started with. Updating is the auditor's choice |

These follow [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-020_SERVICE_DELIVERY_AND_FIELD_OPERATIONS_STANDARD|FEIP-STD-020]] sections 13 and 14 and [[08_FEIS_Engineering_Intelligence_Systems/FEIP-SEC-ADD-001_FIELD_SERVICE_SECURITY_PRIVACY_AND_TRUST_CONTROLS|FEIP-SEC-ADD-001]] section 6.

## 7. The records

```mermaid
erDiagram
  FIRM ||--o{ CLIENT : serves
  CLIENT ||--o{ BUILDING : owns
  BUILDING ||--o{ AUDIT : has
  BUILDING ||--o{ AREA : contains
  AREA ||--o{ EQUIPMENT : holds
  AUDIT ||--o{ BILL : uses
  AUDIT ||--o{ SITE_TASK : plans
  SITE_TASK ||--o{ READING : produces
  EQUIPMENT ||--o{ READING : has
  INSTRUMENT ||--o{ READING : takes
  READING ||--o{ PHOTO : proves
  READING ||--o{ REVIEW : receives
  AUDIT ||--o{ ASSUMPTION : records
  AUDIT ||--o{ RESULT : calculates
  AUDIT ||--o{ MEASURE : recommends
  AUDIT ||--o{ REPORT_ISSUE : publishes
```

| Record | Must hold |
|---|---|
| Building | Gross floor area **and** the areas the DOE index needs: car park, data centre, leasable, vacancy; operating hours; number of rooms; **past audits (level, date filed) and the DOE type of each year** |
| Bill or generation log | Energy source (including generator and solar output), start and end dates, quantity, unit, cost, peak demand, meter, scan |
| Equipment | Type, tag, area, panel, quantity, nameplate values, system group, whether it feeds electricity or burns fuel |
| Reading | Values, units, machine state, instrument, person, phone time, server time, photos, form version, earlier reading replaced |
| Running hours | Hours, period and how they are known |
| Instrument | Maker, model, serial, last calibration, next due, certificate |
| Assumption | Value, reason, source, person, date |
| Result | Formula and version, inputs, answer, time calculated |
| Measure | Saving, cost, basis of each, payback, life, priority, risk |
| Report issue | Revision, frozen copy of the data, checks passed, who signed, portal receipt |

One owner per fact: equipment identity follows [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-003_ASSET_INTELLIGENCE_MODULE_STANDARD|FEIP-STD-003]], calculations [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-006_ENGINEERING_CALCULATION_ENGINE_MODULE_STANDARD|FEIP-STD-006]], reports [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-007_ENGINEERING_REPORT_AND_DOCUMENT_INTELLIGENCE_MODULE_STANDARD|FEIP-STD-007]], and history [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-019_ENGINEERING_DATA_INTEGRITY_AND_TRANSACTION_LINEAGE_STANDARD|FEIP-STD-019]].

## 8. How it is made: three ways, one pick

| Way | Good | Weak |
|---|---|---|
| **A. One shared code base: web app for the office, the same code wrapped as an Android app with its own encrypted database (picked)** | One set of formulas for phone and office. Fits what FDG already runs (Supabase, Vercel, Android files sent by link) | The wrapper needs careful testing with camera and storage |
| B. Web page only, saved to the phone's home screen | Cheapest and quickest | The browser may clear stored data. That is a poor place for a day of readings |
| C. Two separate native apps | Best phone feel | Two code bases, two sets of formulas, about twice the upkeep |

**Parts:** Android app with an encrypted SQLite database and a send queue; web workspace; PostgreSQL with row-level security; private photo storage; one calculation library with no screen code, used by both sides; a report builder that makes Word and PDF.

**Where AI may help:** reading a nameplate photo or a bill scan as a *suggestion* a person confirms, and drafting plain paragraphs from finished results. **Where it may not:** creating a reading, choosing an assumption, doing the arithmetic, or judging compliance. AI is off unless the client agrees in writing that their data may be sent to it.

## 9. Links to other FDG systems

| System | Link | When |
|---|---|---|
| FEIS solar tools | Send the 12-month load; get back a solar measure | Version 2 |
| FEIS drawing takeoff | Bring in measured areas | Version 2 |
| FBPOIS and FMIS | Bring in the equipment list and running hours; send accepted measures as work requests | Version 2, after their open source-to-build items are closed |
| FLIS | Owns the legal requirement records. This branch only refers to them | From the start |
| DOE portal | A checklist and a data sheet for a person to type or upload. No automatic login or filing | Version 1 |

The larger picture idea, an energy flow from the utility meter to systems to machines, is already recorded in [[17_FDG_Platform_Intelligence_System/09_Platform_Knowledge_History/Conversation_Compilations/FPIS_FEIS_FBPOIS_Full_Conversation_Compilation_2026-09-08/03_FEIS_Engineering_Experience/FDG Engineering Energy Audit Experience|FDG Engineering Energy Audit Experience]]. Version 1 includes the flow chart; the 3D building waits.

## 10. Keeping client data safe

- Each firm and client is separated on the server, not only hidden on the screen. Tests must prove that one client cannot open another's data.
- Photos avoid guests and staff. The app reminds the technician, and lets them blur a face.
- Location is recorded only if the audit needs it, and only at the moment of a reading.
- Real client data never goes in this public repository, in test data or in screenshots.
- The firm agrees with each client how long data is kept. The app can export everything and then delete it.
- Before any real client uses it: [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0805 - JWT Session Revocation and Account Deletion Gate|FSIS-0805]] and [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]].

## 11. Build order

Each step ends with something a person can try. No step starts until the one before is accepted.

| Step | What you can try at the end | Accepted when |
|---|---|---|
| 0. Paper trial | One technician uses the printed forms on five machines | The forms are corrected. No code |
| 1. Formulas | A small calculator page | All test answers in FEIS-EA-0003 match, and a qualified engineer has checked them |
| 2. Field to desk | Record one pump offline, send it, accept or return it | Passes the offline tests below on a real phone |
| 3. All equipment and bills | A full site list and 12 months of bills | One small building is recorded from start to finish |
| 4. Balance and savings | Use by system, big users, measures | The gap to the bill is shown and explained |
| 5. Report | A complete Word and PDF draft | Every number opens its source; every report check runs |
| 6. Side-by-side trial | The app and the usual method on the same building | A certified auditor compares the two and signs what is right and wrong |

**Must-pass tests**

1. Eight hours in flight mode with 150 readings and 300 photos; nothing is lost after sending.
2. Kill the app in the middle of saving and in the middle of sending; nothing is lost or doubled.
3. Send the same batch three times; the server holds one copy.
4. Two phones change the same machine; both versions are kept and shown.
5. A technician from client A asks the server for client B's data and is refused.
6. A returned reading cannot reach the report.
7. Change one bill; every table, chart and sentence that uses it changes, and the issued report does not.
8. Break each rule in the check list on purpose; the report is blocked each time with a plain reason.
9. Energy use that crosses a DOE type limit by 1 kWh changes the type, and the audit level follows the past-audit rules.

## 12. Risks

| Risk | What we do |
|---|---|
| DOE rules or portal change | Rules carry a date and version. Someone re-checks FEIS-EA-0004 before every audit |
| The official DOE audit form has not been seen | Listed as open below. The template is ours until it is confirmed |
| Unsafe measuring at live panels | The app never tells an unqualified person to open a panel. Live readings need a named, qualified person and the site's own permit |
| Neat screens hide weak data | Each result shows whether it is measured, from a bill, from a nameplate or assumed |
| Technicians find it slower than paper | Step 0 and the time targets decide this before money is spent |
| The software freeze | No build until the founder starts it, preferably with a firm that will use it on a real audit |

## 13. My choices, for you to correct

1. **Hotels and commercial buildings first.** Industrial rules have different limits.
2. **Android first**, iPhone later.
3. **English screens**, short words; Filipino or Cebuano labels can be added.
4. **The auditor signs the PDF**, not a button inside the app.
5. **The balance limit is 10%**, and calculated against measured is 20%. These are FDG starting values, not DOE limits.
6. **Each firm has its own space**, so one firm's client data is never seen by another.

## 14. Still open

| # | Question | Who can answer |
|---|---|---|
| 1 | The current DOE audit report form or outline, and the January 2025 portal guidelines, which would not open | A certified auditor with access to the DOE portal |
| 2 | The DOE's latest fuel conversion factors | Same |
| 3 | Written permission from the auditor and the building owner before any real audit is used as a test case | The founder |
| 4 | Who owns the finished app and its method if an outside auditor helps design it | The founder, with a lawyer |
| 5 | Which instruments the technicians really carry, and whether a three-phase power meter is one of them | The auditing firm |
| 6 | Who will be the first real user, and on which building | The founder |

## 15. Status

PROPOSED. No code, no installed tool, no engineer's review and no DOE confirmation. Approval of this blueprint does not lift the software freeze; the founder does that separately.
