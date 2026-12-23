---
id: estimators-handbook
number: 10
kind: guide
version: 1
title: MEP Estimators Handbook
summary: Take off quantities, price labor and materials, add overhead and profit correctly, and avoid the usual traps.
source: SRC-FDG-METHOD | Arithmetic; the numbers in the examples are recalculated by the builder
related: estimate-boq price-book job-cost-tracker rfi-register
---
## What an estimate must do
An estimate answers three questions. What must be supplied and done? What will it cost us? What price should we offer? Keep the three apart. Cost is a fact you try to predict. Price is a business decision.

## From documents to price
1. Read everything: drawings, specifications, schedules, contract terms, and the instructions to bidders.
2. List what is included, excluded and unclear. Send questions early.
3. Visit the site. Look at access, height, storage, working hours, power, and existing services.
4. Take off the quantities.
5. Get supplier and subcontractor quotations for the same scope.
6. Price labor, tools, equipment and site costs.
7. Add contingency, overhead and profit.
8. Have another person check the big numbers.
9. Write clear assumptions and exclusions in the offer.

## Quantity takeoff
Work the same way every time: one system, one floor, one drawing at a time. Mark each item on the drawing as you count it. Keep the raw count apart from the waste allowance.
| Item | Measure by | Do not forget |
| --- | --- | --- |
| Sheet metal duct | Weight or surface area | Joints, stiffeners, hangers, sealant, access doors |
| Pipe | Length for each size | Fittings, valves, unions, supports, painting |
| Insulation | Surface area or length | Fittings, cladding, tape and adhesive |
| Equipment | Each | Lifting, bases, vibration isolators, start-up |
| Diffusers and grilles | Each | Boxes, flexible duct, dampers |
| Controls | Points | Cable, panels, programming, testing |

## Duct weight
= Weight (kg) = perimeter (m) x length (m) x thickness (mm) x 7.85
```example Rectangular duct
600 x 300 mm duct, 12 m long, 0.7 mm steel
Perimeter 1.8 m, surface 21.6 m²
Weight = 21.6 x 0.7 x 7.85 = 118.7 kg
With 15% for seams and waste = 136.5 kg
check: 2*(0.6+0.3) = 1.8
check: 1.8*12 = 21.6
check: 21.6*0.7*7.85 = 118.7
check: 118.7*1.15 = 136.5
```

## Labor
= Labor cost = quantity x hours per unit x cost per hour
Use hours from your own finished jobs whenever you can. Then correct for height, congestion, night work, an occupied building, or a short schedule.
The cost of an hour is more than the wage. Add the employer's contributions, 13th month pay, leave, insurance, tools, transport, and time lost to rain and waiting.
```example Cost of one labor hour
Daily wage 800, paid for 313 days a year = 250400
Contributions, 13th month, leave and insurance, taken as 35% more = 338040
Productive hours: 290 days x 7 hours = 2030
Cost for each productive hour = 166.52
check: 800*313 = 250400
check: 250400*1.35 = 338040
check: 290*7 = 2030
check: 338040/2030 = 166.52
```
> The wage, 35% and day counts are only for illustration. Use your payroll and the current labor rules.

## Markup is not margin
Markup is added to cost. Margin is the share of the price that you keep. Confusing them is one of the most expensive mistakes in contracting.
= Price = cost x (1 + markup)
= Price = cost / (1 - margin)
```example Cost 100,000
With 25% markup: price 125000, and margin 20%
For 25% margin: price 133333, and markup 33%
check: 100000*1.25 = 125000
check: (1-100000/125000)*100 = 20
check: 100000/(1-0.25) = 133333
check: (133333/100000-1)*100 = 33
```

## Site costs people forget
- Permits, tests, inspections and drawings for approval.
- Scaffold, lifts, cranes and storage.
- Temporary power and water, safety gear and a safety officer.
- Delivery, unloading and moving materials between floors.
- Cleaning, hauling waste, and repairing finishes.
- Commissioning, training, manuals and as-built drawings.
- Warranty visits and spare parts.
- Interest on money held as retention.

## Contingency
Contingency covers known uncertainty, not mistakes. Set it by risk. A repeat job with full drawings may need little. Work above an old ceiling with no drawings needs more. Show it as its own line in your internal sheet.

## Comparing supplier quotations
Put them side by side for the same scope: model, capacity at your conditions, delivery point, taxes, delivery time, validity, warranty, start-up and payment terms. The cheapest quotation is often missing something.

## Check before you submit
1. Do the totals add up when worked out another way?
2. Is the cost per ton or per square metre close to similar jobs? If not, why?
3. Are the five largest items backed by written quotations?
4. Are taxes treated the same way throughout?
5. Is the price valid for a stated period?
6. Are exclusions easy to find, and polite?

## After you win
Turn the estimate into the job budget on the first day. Compare actual cost with it every week. The difference is your best teacher for the next bid. The job cost tracker and bill of quantities in this library do this for you.
!> Never share a competitor's price or agree on prices with other bidders. It is illegal in public bidding, and can end a business.
