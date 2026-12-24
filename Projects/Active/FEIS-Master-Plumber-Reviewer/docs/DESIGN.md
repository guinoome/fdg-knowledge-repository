# Design system and accessibility

Built with the UI UX Pro Max skill (FPIS-UX-0007, run as the Claude Code plugin; the repository bootstrap script failed with `unknown option '--dry-run'`) and the data-visualisation skill for the charts. Tokens live in `app/src/main/java/ph/fdg/feis/mpreviewer/ui/theme/Theme.kt`.

## Direction

A calm, high-legibility study tool for adults who may be outdoors or on a job site. The look is close to the "trustworthy professional" palettes the skill suggested: deep teal primary, a blue secondary, a warm amber for caution. It uses the **system sans-serif** rather than a downloaded font, because the app must work fully offline and render well on any phone. Body text is 16 sp on 24 sp line height. Timers use tabular figures.

## Colour tokens and measured contrast

WCAG 2.x contrast ratios, computed from the hex values in `Theme.kt`.

| Pair | Light | Dark |
|---|---|---|
| Body text on surface (`onSurface`) | 17.85 | 14.29 |
| Secondary text on surface (`onSurfaceVariant`) | 7.58 | 8.30 |
| Secondary text on background | 7.18 | 8.93 |
| Button text on primary | 5.47 | 7.87 |
| Text on primary container | 10.21 | 7.73 |
| Primary as text or links | 5.47 | 9.87 |
| Secondary as text | 5.93 | 9.12 |
| Error as text | 6.47 | 8.26 |
| Correct (green) as text | 5.02 | 11.24 |
| Caution (amber) as text | 6.79 | 10.40 |
| Outline, a non-text boundary (needs 3:1) | 4.76 | 3.66 |
| Meter fill on its track (needs 3:1) | 4.49 | 5.34 |

All text pairs pass AA (4.5:1), and all non-text boundaries pass 3:1. The light outline was changed from `#94A3B8` (2.56:1, failing) to `#64748B`.

## Dashboard and library (0.2.0)

- The dashboard has two large cards, one per section, each with an icon, a name, what is inside and its version. Settings and About sit below them. The whole card is the touch target.
- The library's list is one search box, four filter chips (All, Guides, Calculators, Templates) and the 22 titles in their numbered order.
- A guide opens with short sections that expand one at a time or all at once. Formulas, examples, notes and warnings each have their own tinted block, and warnings also carry an icon and the word "Warning" for TalkBack.
- A calculator shows its main answer large and the rest as rows. It works while you type. A wrong value is explained under its own box, and the answer is hidden until it is fixed.
- Table rows are read out as "heading: value".

## Live diagrams and exams (0.3.0)

- A drawing sits in a card with one round handle to drag. Only a finger that lands on the handle drags; anywhere else the page scrolls. Sliders and one-step buttons below do the same job for people who cannot drag, and for TalkBack.
- The value being set is always written out beside its slider. Each drawing has a spoken description with its readings.
- Colours come from the theme, so drawings follow light and dark mode. Words on a drawing sit on a plate of the background colour. Clean water is blue, waste water amber, and vents are dashed as well as teal.
- The house has lettered buttons of 48 dp beside its parts, joined by lines, so no pipe has to be hit exactly.
- An open exam task shows only what is given. After *Check answer* the verdict has an icon and a word, and a ring with a check mark shows the right place.
- *I don't know* is always there. It counts as wrong and shows the solution. Leaving needs no question, because every checked task is already saved.
- Calculator charts use one colour and one zero line, with the name and number beside each bar.

## Status is never colour alone

- Answer options show an icon **and** a word: *Correct*, *Your answer, incorrect*, *Correct answer*. The TalkBack description of each option includes the verdict.
- The exam navigator marks answered (●) and flagged (F) questions with symbols as well as colour.
- The timer turns red at five minutes or less, and the warnings at 5 minutes and 1 minute also appear as text snackbars.
- Topic meters below the practice pass mark show a warning icon and the words "Below the practice pass mark".

## Charts

- **Topic meters** (results and history) list the name, a bar and the figure on each row. The bar is a 12 dp primary fill with a rounded data end, on a lighter track of the same hue. The practice pass mark is a dashed tick, taller than the bar, on a 4.5 dp surface halo, so it stays visible over the fill (fill against tick alone was 1.38:1 light and 1.19:1 dark). A key names the tick "Practice pass mark X% (a practice setting, not the official rule)".
- **Score trend** (history, last 10 exams) uses a 2 dp line, 8 dp dots on a 6 dp surface halo, hairline gridlines at 0, 50 and 100%, a dashed pass-mark reference line, and a "Latest" label. With fewer than two exams it shows a stat tile instead. Each chart carries a full text description for TalkBack, and the meter list is itself the table view.

## Touch, layout and motion

- Every control is at least 48 × 48 dp; answer options are at least 56 dp tall.
- Content is limited to a 720 dp readable width on tablets and landscape.
- Edge-to-edge with system-bar insets handled by the scaffold.
- Movement in a drawing shows something: water runs faster when the flow is faster, a needle turns with the pressure. Two small touches are there only for life: the turning fan and the floating drop on the Dashboard.
- Every drawing can be paused. When the phone has animations switched off, everything starts still, the score fills at once and a flush shows its result directly.
- Text scales with the system font size times the in-app text size (0.85–1.6).

## Pending checks on a real device

A TalkBack walkthrough, 200% font scale, landscape, a small phone (360 dp), and outdoor glare. They need a phone or emulator. Neither is installed on the build PC.
