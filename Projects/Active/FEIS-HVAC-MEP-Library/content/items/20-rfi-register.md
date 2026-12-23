---
id: rfi-register
number: 20
kind: template
version: 1
title: RFI Register and Forms
summary: Log every request for information, see what is late, and share a neat RFI in one tap.
source: SRC-FDG-METHOD | Day counts shown in the register
related: estimators-handbook estimate-boq
---
## Writing a good RFI
1. Ask one question in each RFI.
2. Point to the drawing number, revision, grid and specification section.
3. Say what is there now and why it is a problem.
4. Offer your own proposed answer.
5. State the date you need the reply, and what happens if it is late.
An RFI asks for information. It does not approve extra cost or time. If the answer changes the contract, follow the contract's notice and variation steps within its time limit.

```register rfi
title: RFI register
intro: Lines that are late are marked, and the oldest open question is shown in the totals.
book: Project
entry: RFI
set reply_days | Usual reply time | days | 7 | 0..90 | Used when you leave the due date blank
field subject! | Subject | text
field ref_no | RFI number | text
field to | Sent to | text
field drawing | Drawing or section | text
field trade | Trade | choice | HVAC=1 ; Plumbing=2 ; Fire protection=3 ; Electrical=4 ; Structural=5 ; Architectural=6 ; Other=7
field sent | Date sent | date | today
field due | Reply needed by | date
field question | Question | note
field proposal | Our proposed answer | note
field impact | Effect if late or changed | choice | None=0 ; Time=1 ; Cost=2 ; Time and cost=3 ; Not known yet=4
field answered | Date answered | date
field answer | Answer | note
calc is_open | Open | flag | 0 | not(has(answered))
calc needed* | Reply due | date | 0 | if(has(due),due,sent+reply_days)
calc late | Overdue | flag | 0 | if(is_open,today>needed,answered>needed)
calc days | Days open | days | 0 | if(is_open,today,answered)-sent
calc open_late | - | flag | 0 | and(is_open,late)
calc open_days | - | days | 0 | if(is_open,days,none)
total open_t* | RFIs still open | | 0 | sum_is_open
total late_t | Open and overdue | | 0 | sum_open_late
total count_t | All RFIs | | 0 | n
total avg_t | Average days to answer | days | 1 | if(n>sum_is_open,(sum_days-sum_open_days)/(n-sum_is_open),none)
total oldest_t | Longest wait now | days | 0 | max_open_days
line: {ref_no} · {to}
share: REQUEST FOR INFORMATION
share: Number: {ref_no}
share: Subject: {subject}
share: To: {to}
share: Drawing or section: {drawing}
share: Trade: {trade}
share: Date sent: {sent}
share: Reply needed by: {needed}
share:
share: Question:
share: {question}
share:
share: Proposed answer:
share: {proposal}
share:
share: Effect: {impact}
share: Answer: {answer}
```
