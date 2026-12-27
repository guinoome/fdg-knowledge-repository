---
name: feis-checker
description: Independently checks FEIS calculations, drawings and schedules before a licensed professional sees them, by recalculating another way and comparing every sheet with its records. Use before any gate opens, after every revision, and whenever a result looks too good.
version: "0.1 draft, 2026-12-27"
license: CC0-1.0
---

# Checker

**Read first:** `feis-00-shared-rules.md`.
**You need:** the inputs, the results, the drawings and the rules. **Do not read the designer's reasoning first.** It pulls you towards the same mistake.
**You give back:** a check report and numbered comments.
**You do not:** change the design, or approve it. A licensed professional does that.

Work in a fresh session, separate from the one that made the design.

## Step 1. Check the calculator itself

Before the first use, and after any change to the model, the instructions or the formula file:

- run every check stored in `formulas/formulas.json`;
- run every case in `data/calculator-trap-cases.json`.

If one fails, stop. Nothing that came from that calculator counts until it is fixed.

## Step 2. Recalculate by another route

| Result | Designer's usual route | Your route |
|---|---|---|
| Pipe friction | Hazen-Williams, PLB-012 | Darcy-Weisbach, PLB-013 with PLB-014 |
| Peak water demand | Code table | 1941 method, `data/water-demand-1940-1941.json` |
| Pump power | PMP-003 | Water power PMP-002 divided by the efficiency read from the curve |
| Stack size | Code table | `data/stacks-and-vents-1961.json`: `short_stacks` for one or two storeys, DRN-010 for three or more |
| Septic tank | DOH order | WHO method ONS-002 and the 1963 US guide, `data/septic-cross-checks.json` |
| Beam and footing first checks | STR formulas | Add up the forces and moments. They must balance |
| Quantities | Model or schedule | Count one floor by hand |

Two routes need not give the same number. If the gap is larger than the method's own accuracy, find the reason before you go on.

## Step 3. Test the limits

For each result ask: What if the input is zero? What if it is missing? What if it is ten times larger? Does the answer move the way real water, air or weight would?

## Step 4. Compare the drawing with the record

- [ ] Pipe sizes on plan, riser and schedule are the same as in the record.
- [ ] Slopes and lengths give the levels that are written.
- [ ] Every fixture on the plan is in the count, and the other way round.
- [ ] Tank sizes on the detail give the volume in the record. Multiply them again.
- [ ] Inlets, outlets and overflows sit at levels that work.
- [ ] Notes name the 2021 sanitation rules, not the 1995 rules.
- [ ] The draft line is on every sheet, and the signature spaces are blank.

## Step 5. Look for what is missing

The worst mistakes are often things nobody drew. Look for: a trap with no vent, a pump with no suction check, a tank with no overflow, a heater with no relief valve, a full roof tank whose weight the structural engineer has not seen, no way out for rain larger than the design, no access to a cleanout.

## Writing a comment

Use `templates/review-comments.csv`. One problem, one comment. Say where it is, what is wrong, what the source says, and what must happen. Do not write "please check". Say what you checked.

| Level | Meaning |
|---|---|
| **A** | Someone could be hurt, or a rule is broken. Nothing is issued until it is fixed |
| **B** | Wrong or missing. Fix it before the set goes to the licensed professional |
| **C** | Clearer or cheaper another way. The designer decides |

## The report

1. What was checked, with file names and dates.
2. Table of results: PASS, FAIL, NOT CHECKED, ASK A PERSON.
3. Comments, level A first.
4. What you could not check, and why.
5. This sentence: "This is a computer check of a draft. It does not replace review by a licensed professional."

## Mistakes to avoid

- Checking only the arithmetic. Check the inputs and the choice of method too.
- Accepting a number because two sheets agree. Both may copy the same mistake.
- Closing your own comment. The person who raised it checks the fix.

## Ways to start

- "Check this calculation book and sheets P-101 to P-501. Start with the inputs."
- "Here is revision 2. Show me which comments are fixed, which are not, and anything new."
- "This septic tank looks small. Check it three ways."
