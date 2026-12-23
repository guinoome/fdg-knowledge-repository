# Writing a library title

One Markdown file per title in `items/`, named `NN-short-name.md`. The builder refuses anything it does not understand and says which line.

## Header

```
---
id: pump-head
number: 13
kind: calculator            guide, calculator or template
version: 1
title: Pump Head and Pipe Sizing
summary: One sentence for the list.
source: SRC-FEMP-OM3 | 9.9, affinity laws        a source id from sources.json, then where in it
related: pipe-design chilled-water
---
```

## Text

| Write | To get |
|---|---|
| `## Heading` | A section that opens and closes |
| a plain line | A paragraph; `**bold**` works |
| `- item` or `1. item` | A list or numbered steps |
| `= formula` | A formula line |
| `> text` | A note |
| `!> text` | A safety warning |
| a Markdown table | A table, three columns at most |

A worked example shows its lines as written. Lines that start with `check:` are not shown; they are recalculated when the pack is built, so a wrong number in an example stops the build.

````
```example Fan power
Air power = 2.5 m³/s x 600 Pa = 1500 W
check: 2.5*600 = 1500
```
````

## Calculators

````
```tool pump-power
title: Pump power
intro: Optional line under the title.
in q | Water flow | L/s | 5 | 0.01..2000 | Optional help | optional condition for showing it
choice shape | Shape | Round=1 ; Rectangular=2
let rho = rhowat(t)
out power* | Power | kW | 2 | rho*9.80665*q*h/1e6
warn power>75 | Shown in amber when the condition is true.
stop q<0.1 | Shown in red.
method: How it is worked out, in words.
assume: What it takes for granted.
```
````

- `in`: name, label, unit, usual value, allowed range. `let` is a working step. `out`: name, label, unit, decimal places, formula. The `*` marks the main answer.
- Formulas know `+ - * / ^`, one comparison (`< <= > >= == !=`), `pi`, `none`, and the functions `min max abs sqrt exp ln log10 sin cos tan asin acos atan round ceil floor if and or not has next solve`, plus those in `functions.json`. `solve(x, low, high, formula)` finds the x that makes the formula zero. `next(value, 100, 125, ...)` gives the next standard size.

## Trackers

````
```register expenses
title: Expense log
book: Month or project      what one set of entries is called
entry: Expense
set limit | Budget | PHP | 0 | 0..1e12
field what! | What it was for | text          ! means it must be filled in
field kind | Kind | choice | Materials=1 ; Fuel=2
field day | Date | date | today
field amount | Amount | number | | 0..1e12
calc spent* | Amount | PHP | 2 | amount
total sum_t* | Spent | PHP | 2 | sum_spent
line: {day} · {kind}
share: {what}: {spent}
```
````

- Fields are `text`, `note`, `number`, `date` or `choice`. A blank number uses its usual value, or counts as "not filled in" when it has none (`has(x)` tests for that).
- `calc` works on one entry. `total` works on all of them, with `n`, `sum_x`, `max_x` and `min_x`. Label a helper column `-` to use it in totals without showing it.
- The unit `flag` shows yes or no, and `date` shows a date. `today` is today's date.

## Checklists

````
```checklist pump
title: Pump
# Every month
- Check the seal for leaks | Optional detail
```
````

## Rules for content

- Write in your own words. Do not copy tables, figures or text from a book, a standard, a course or another product.
- Cite a source you have actually read, with the exact place in it. If a value could not be read in the original, say so.
- Do not quote a Philippine code value without the official text in hand.
- Only a licensed professional may mark content as reviewed. An AI assistant may not.
