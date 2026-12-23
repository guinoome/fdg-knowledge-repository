---
id: job-cost-tracker
number: 22
kind: template
version: 1
title: Business and Job Cost Tracker
summary: Follow the profit and unpaid balance of every job, log expenses, and find your break-even sales.
source: SRC-FDG-METHOD | Arithmetic shown in each total
related: estimate-boq price-book estimators-handbook
---
## Three habits
1. Open a line for each job on the day you win it, with the contract price and the budget.
2. Add costs every week, while the receipts are still in your hand.
3. Look at the unpaid balance and the jobs over budget before you buy anything new.
> This is a working record, not an official book of accounts. Keep receipts and proper books for tax, and ask your accountant about VAT and withholding.

```register jobs
title: Jobs
intro: Amounts without VAT, so that profit is easy to see.
book: Year or branch
entry: Job
set ohead | Overhead charged to each job | % | 10 | 0..100 | As a share of the contract price
field job! | Job | text
field client | Client | text
field status | Status | choice | Quoted=1 ; Won=2 ; In progress=3 ; Finished=4 ; Paid=5 ; Lost=6
field start | Start date | date | today
field contract | Contract price | number | 0 | 0..1e12
field changes | Approved changes | number | 0 | -1e12..1e12
field budget | Cost budget | number | 0 | 0..1e12
field labor | Labor cost so far | number | 0 | 0..1e12
field mats | Materials so far | number | 0 | 0..1e12
field subs | Subcontractors so far | number | 0 | 0..1e12
field other | Other costs so far | number | 0 | 0..1e12
field collected | Collected so far | number | 0 | 0..1e12
field notes | Notes | note
calc active | Counts as won | flag | 0 | and(status>=2,status<=5)
calc price | Price with changes | PHP | 2 | contract+changes
calc cost | Cost so far | PHP | 2 | labor+mats+subs+other
calc profit* | Profit after overhead | PHP | 2 | price-cost-price*ohead/100
calc margin | Profit as a share of the price | % | 1 | profit/price*100
calc overbudget | Over budget | flag | 0 | and(budget>0,cost>budget)
calc balance | Still to collect | PHP | 2 | price-collected
calc won_price | - | PHP | 2 | if(active,price,0)
calc won_profit | - | PHP | 2 | if(active,profit,0)
calc won_balance | - | PHP | 2 | if(active,balance,0)
total profit_t* | Profit on won jobs | PHP | 2 | sum_won_profit
total sales_t | Sales won | PHP | 2 | sum_won_price
total margin_t | Average margin | % | 1 | profit_t/sales_t*100
total collect_t | Still to collect | PHP | 2 | sum_won_balance
total over_t | Jobs over budget | | 0 | sum_overbudget
line: {client} · {status}
share: {job} ({client}), {status}
share: Price PHP {price}, cost PHP {cost}, profit PHP {profit}
share: Collected PHP {collected}, balance PHP {balance}
```

```register expenses
title: Expense log
book: Month or project
entry: Expense
set limit | Budget for this book | PHP | 50000 | 0..1e12
field what! | What was bought or paid | text
field day | Date | date | today
field kind | Kind | choice | Materials=1 ; Labor=2 ; Fuel and transport=3 ; Tools=4 ; Rent and utilities=5 ; Subcontractor=6 ; Permits and taxes=7 ; Other=8
field amount | Amount | number | 0 | 0..1e12
field supplier | Supplier and receipt number | text
field forjob | For which job | text
calc spent* | Amount | PHP | 2 | amount
total sum_t* | Spent | PHP | 2 | sum_spent
total left_t | Left in the budget | PHP | 2 | limit-sum_spent
total big_t | Largest expense | PHP | 2 | max_spent
line: {day} · {kind}
share: {day} {what}: PHP {amount} ({supplier})
```

```tool break-even
title: Break-even sales
intro: How much you must sell each month before you earn anything.
in fixed | Fixed costs | PHP/month | 90000 | 0..1e10 | Rent, office pay, vehicles, loans, phone
in direct | Direct cost for each 100 of sales | % | 65 | 0..99 | Materials, labor and subcontractors
in goal | Profit you want | PHP/month | 40000 | 0..1e10
in ticket | Average job price | PHP | 15000 | 1..1e10
out even* | Sales to break even | PHP/month | 0 | fixed/(1-direct/100)
out target | Sales to reach your profit | PHP/month | 0 | (fixed+goal)/(1-direct/100)
out jobs_even | Jobs to break even | jobs/month | 0 | ceil(even/ticket)
out jobs_goal | Jobs to reach your profit | jobs/month | 0 | ceil(target/ticket)
method: Each peso of sales leaves (1 - direct cost share) to pay the fixed costs. Divide the fixed costs by that share.
```
