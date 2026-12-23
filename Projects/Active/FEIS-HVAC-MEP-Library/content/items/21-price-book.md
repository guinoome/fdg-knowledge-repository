---
id: price-book
number: 21
kind: template
version: 1
title: Flat-Rate Price Book
summary: Set your hourly rate once, then build a price list for common jobs that covers your real costs.
source: SRC-FDG-METHOD | Arithmetic shown in each result
related: job-cost-tracker estimators-handbook estimate-boq
---
## Why flat rates
The customer knows the price before the work starts, and a skilled technician is not punished for being fast. It works only if the hourly rate behind it covers wages, travel, overhead and profit. Work out your rate first, then price the tasks.
> The sample numbers are placeholders. Use your own payroll and expenses.

```tool labor-rate
title: Your hourly rate
in techs | Technicians | people | 2 | 1..500
in pay | Pay for each technician | PHP/month | 22000 | 0..1000000
in extra | Contributions, 13th month, leave | % | 35 | 0..200
in fixed | Shop, vehicles, phone, admin | PHP/month | 35000 | 0..100000000
in days | Working days | days/month | 24 | 1..31
in hours | Paid hours in a day | h | 8 | 1..16
in billed | Share of hours you can bill | % | 60 | 5..100 | Travel, quotations and waiting are not billable. 50 to 70% is common
in margin | Profit margin wanted | % | 20 | 0..80
out rate* | Charge for each hour | PHP/h | 0 | cost_h/(1-margin/100)
out cost_h | Your cost for each billed hour | PHP/h | 0 | total/bill_h
out total | Total monthly cost | PHP | 0 | techs*pay*(1+extra/100)+fixed
out bill_h | Hours you can bill in a month | h | 0 | techs*days*hours*billed/100
out sales | Labor sales needed each month | PHP | 0 | rate*bill_h
warn billed>80 | Few service companies can bill more than 80% of their paid hours. Check this against your job records.
method: Monthly cost = wages with contributions + fixed costs. Divide by the hours you can bill.
method: Rate = cost per hour / (1 - margin).
assume: Materials are priced separately. VAT is not included.
```

```register price-list
title: Price list
intro: One line for each standard task.
book: Price book
entry: Task
set rate | Charge for each hour | PHP/h | 1200 | 0..1000000 | From the hourly rate calculator
set markup | Markup on materials | % | 25 | 0..500
set minimum | Lowest charge for a visit | PHP | 800 | 0..1000000
set vat | VAT | % | 12 | 0..50 | Enter 0 if you are not VAT-registered
set member | Discount for service contract customers | % | 10 | 0..90
field task! | Task | text
field code | Code | text
field cat | Group | choice | Cleaning=1 ; Repair=2 ; Installation=3 ; Electrical=4 ; Refrigerant=5 ; Inspection=6 ; Other=7
field hours | Usual hours, with travel | number | 1 | 0..1000
field people | Technicians needed | number | 1 | 0..50
field mats | Materials cost | number | 0 | 0..1e9
field included | What is included | note
calc labor | Labor | PHP | 0 | hours*people*rate
calc matprice | Materials with markup | PHP | 0 | mats*(1+markup/100)
calc net | Price before VAT | PHP | 0 | max(minimum,labor+matprice)
calc price* | Price to the customer | PHP | 0 | ceil(net*(1+vat/100)/10)*10
calc contract | Service contract price | PHP | 0 | ceil(net*(1-member/100)*(1+vat/100)/10)*10
total count* | Tasks in the book | | 0 | n
total lowest | Lowest price | PHP | 0 | min_price
total highest | Highest price | PHP | 0 | max_price
line: {code} {cat}
share: {code} {task}
share: Price: PHP {price} (service contract: PHP {contract})
share: Includes: {included}
```
