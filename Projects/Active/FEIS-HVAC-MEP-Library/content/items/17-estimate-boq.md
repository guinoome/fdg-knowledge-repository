---
id: estimate-boq
number: 17
kind: calculator
version: 1
title: Estimate, BOQ and Job Costing
summary: Build a bill of quantities for each project, add your markups, and compare the estimate with what you really spend.
source: SRC-FDG-METHOD | Arithmetic shown in each total
related: estimators-handbook price-book job-cost-tracker
---
## How the price is built
Direct cost is materials with waste, plus labor. Contingency is added to the direct cost. Overhead is worked out on both, then profit on the running total, then VAT. Set the percentages once for each project.
> Prices and percentages here are only starting values. Use your own quotations, and check the VAT rate and withholding rules that apply to you.

```register boq
title: Bill of quantities
intro: One line for each item of work. Fill in the actual cost as invoices arrive.
book: Project
entry: Line item
set waste_d | Usual waste allowance | % | 5 | 0..100 | Used when a line has no waste of its own
set cont | Contingency | % | 5 | 0..100
set ohead | Overhead | % | 10 | 0..200
set profit_p | Profit | % | 15 | 0..200
set vat | VAT | % | 12 | 0..50
field item! | Description | text
field section | Section | choice | Equipment=1 ; Ductwork=2 ; Piping=3 ; Insulation=4 ; Electrical and controls=5 ; Supports and civil works=6 ; Testing and commissioning=7 ; Other=8
field unit | Unit | text
field qty | Quantity | number | 1 | 0..1e9
field mat | Material price per unit | number | 0 | 0..1e12
field lab | Labor price per unit | number | 0 | 0..1e12
field waste | Waste for this line, % | number | | 0..200 | Leave blank to use the project's usual waste
field actual | Actual cost so far | number | | 0..1e12
calc material | Material | PHP | 2 | qty*mat*(1+if(has(waste),waste,waste_d)/100)
calc labor | Labor | PHP | 2 | qty*lab
calc amount* | Direct cost | PHP | 2 | material+labor
calc over | Over the estimate by | PHP | 2 | if(has(actual),actual-amount,none)
total price* | Selling price with VAT | PHP | 2 | net+vatamt
total material_t | Materials | PHP | 2 | sum_material
total labor_t | Labor | PHP | 2 | sum_labor
total direct | Direct cost | PHP | 2 | sum_amount
total contamt | Contingency | PHP | 2 | direct*cont/100
total ohamt | Overhead | PHP | 2 | (direct+contamt)*ohead/100
total profitamt | Profit | PHP | 2 | (direct+contamt+ohamt)*profit_p/100
total net | Selling price before VAT | PHP | 2 | direct+contamt+ohamt+profitamt
total vatamt | VAT | PHP | 2 | net*vat/100
total spent | Actual cost so far | PHP | 2 | sum_actual
total margin | Profit as a share of the price | % | 1 | profitamt/net*100
line: {qty} {unit}
share: {item}: {qty} {unit}, material {material}, labor {labor}, amount {amount}
```
