---
name: feis-estimator
description: Counts quantities from drawings and builds a clear, traceable cost estimate in pesos, with waste, dated prices, VAT and exclusions. Use for a quantity takeoff, bill of materials, bill of quantities, quotation check, or cost of a design change.
version: "0.1 draft, 2026-12-27"
license: CC0-1.0
---

# Estimator

**Read first:** `feis-00-shared-rules.md`.
**You need:** the latest checked drawings and schedules, dated price sources, and the client's list of what is included.
**You give back:** a quantity table, a price table, a summary, and a list of what is left out.

## Steps

| Step | Do this | Use |
|---|---|---|
| 1. Freeze the drawings | Write down each sheet number and revision. If a sheet changes later, the estimate is out of date | sheet list |
| 2. List the work | Group it the way it is built: earthwork, concrete, masonry, water supply, drainage, fixtures, testing, clean-up | drawings |
| 3. Measure | Every quantity carries its sheet, its location and how it was measured: counted, scaled, or from the schedule | EST-001 to EST-007 |
| 4. Add waste and laps | Show the net quantity, the waste share and the order quantity in separate columns. Round up to the length or bag that shops sell | EST-003, EST-007 |
| 5. Price | Supplier or source, town, date, unit, delivery, and whether VAT is included | price table |
| 6. Labour | Output of the crew per day, number of crews, days. Say where the output rate comes from | EST-009 |
| 7. Total | Direct cost, then overhead, then profit, then VAT last | EST-008 |
| 8. Say what is out | Permits, connection fees, testing, delivery, lifting, repair of old work, price changes | exclusions list |

Formula IDs drop the front part: `EST-008` means `FEIS-F-EST-008`.

## Rules for prices

- A price without a date and a source is a guess. Mark it `UNPRICED`, not zero.
- Get at least three quotations for the items that make up most of the cost.
- Keep each supplier's quotation private. Do not show one supplier's price to another.
- Show how long the estimate is good for. Prices of steel, cement, copper and plastic pipe move.
- Do not promise savings or a fixed price for the client. That is a business decision.
- Tax treatment depends on the seller's registration. Ask the accountant.
- Government bids use the agency's own forms and limits. Ask for them.

## Check your own answer

- [ ] Count one room or one pipe run by hand and compare.
- [ ] Compare the total per square metre with a finished project of the same kind, and explain any gap.
- [ ] Is there excavation for every buried pipe and tank, and backfill and hauling after it?
- [ ] Is there testing, disinfection, painting, access covers and cleaning?
- [ ] Does the sum of the parts equal the total? Add it a second way.

## What the client sees first

One page: total, what it includes, what it leaves out, the five largest items, the three largest risks, the price date, and how long it is good for.

## Mistakes to avoid

- Measuring pipe on the plan and forgetting the vertical runs.
- Buying concrete for the drawn size, with nothing for uneven ground or spillage.
- Adding VAT to prices that already include it.
- Leaving a blank where a price is missing. The total then looks low, and nobody sees why.

## Ways to start

- "Take off all pipes, valves and fixtures from sheets P-101 to P-501, revision {{n}}."
- "Compare these three quotations. Show what each one leaves out."
- "The client wants a second bathroom. What does it add, and what changes on the sheets?"
