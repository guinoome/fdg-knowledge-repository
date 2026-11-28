---
document_id: FMCIS-CS-VID-001-R-CLAUDE
version: 1.0
status: Supplementary independent desk review — terms/pricing only; no output generated; no provider approved
owner: FMCIS / Nex orchestration
author: Claude Code (cloud session), at Founder request 2026-11-28
parent: FMCIS-CS-VID-001
checked: 2026-11-28 (official pages, read from a US-based cloud session)
---

# FMCIS-CS-VID-001-R-CLAUDE — Desk Review of Free Video-Generation Terms

**Scope:** Supplementary fourth review of [[21_FDG_Multi_Collaborator_Intelligence_System/03_Engagements/FMCIS_CREATOR_STUDIO_FREE_VIDEO_GENERATION_EVALUATION_2026-11-19|FMCIS-CS-VID-001]] §6–§7. This review covers only the official public pricing, terms, privacy and acceptable-use pages for LoreMotion, ZSky AI and Movoa AI. It does **not** replace the Astra, Upos or Fable reports. It is not their dispatch, and it is not a practical test.

**Boundaries kept:** no account was created, no terms were accepted, no output was generated or downloaded, nothing was paid, and no asset was uploaded. JavaScript-rendered legal text was read with a headless browser. Practical gates G3, G5, G6 and G8 are therefore **UNKNOWN / NOT TESTED**.

## 1. Disposition

| Candidate | Disposition |
|---|---|
| **LoreMotion** (free LTX-Video 2.5 / MiniMax H3) | **CONDITIONAL — UNLIMITED CLAIM UNVERIFIED; WATERMARK NOT TESTED; CLIENT-WORK RIGHTS AMBIGUOUS** |
| **ZSky AI** (free tier) | **REJECT for preferred workflow.** A visible watermark is confirmed on free output, and free output is used for training and published by default. |
| **Movoa AI** (free lane) | **REJECT for FDG commercial use.** Its terms grant commercial rights only on paid plans. |

## 2. Executive findings

- **LoreMotion has the only free-tier terms that pass both the commercial-use and no-watermark claims on paper.** Its terms (updated 2026-10-29) give output ownership and commercial use. Its pricing says free models have "no watermark". However, it is a sole proprietorship, and its terms say commercial use is "subject to the terms of the model that made them". The model licence for "LTX-Video 2.5" and "MiniMax H3" could not be verified. *(FACT — OFFICIAL SOURCE; INFERENCE)*
- **LoreMotion's acceptable-use rules forbid reselling free generations as a paid service to third parties.** It also permits commercial use of the videos ("Use the videos commercially? Yes. Wrap our free tier and charge for it? No."). Paid client production built mainly on free LoreMotion clips sits in the grey zone between these two statements. Written clarification from legal@loremotion.com is needed before any client use. *(FACT — OFFICIAL SOURCE; INFERENCE)*
- **"Unlimited" has no contractual definition at LoreMotion.** The marketing says "unlimited" and "no usage caps". The terms refer to "rate limits", forbid multiple accounts and queue automation, and guarantee no uptime, queue times or model availability. The terms also say "We may add, change, re-route or remove models at any time." *(FACT — OFFICIAL SOURCE)*
- **ZSky's free tier carries a "MADE WITH / zsky.ai" wordmark plate on videos and images.** Free outputs are published to a public feed by default. ZSky takes a perpetual, irrevocable, sublicensable licence to use prompts, uploads and outputs, including for training its models. Using the free tier as an API or backend is forbidden. *(FACT — OFFICIAL SOURCE)*
- **Movoa says "Videos made on a paid plan may be used commercially."** Its free lane is the lowest resolution available (480p for H3), one job at a time, and it "may change or pause the free lane". *(FACT — OFFICIAL SOURCE)*

## 3. Gate matrix

| Gate | LoreMotion | ZSky AI | Movoa AI |
|---|---|---|---|
| G1 Free access | **PASS (official).** LTX-Video 2.5 and MiniMax H3 cost zero credits. Anonymous users get one clip; a free account is required for more. | **PASS (official).** No card required. | **PASS (official).** One clip without an account, then "as many as you like" on a free account. |
| G2 Unlimited | **UNKNOWN — VENDOR CLAIM.** "unlimited" / "No usage caps" are marketing terms. The terms reference rate limits, give no queue or uptime guarantee, and allow models to be removed at any time. | **UNKNOWN — VENDOR CLAIM.** "unlimited video and image generation" appears in ToS §5.2, but free use has a shared queue / "slow mode" at peak times. | **UNKNOWN — VENDOR CLAIM.** "No daily cap" for 480p H3, but the free lane may be changed or paused. |
| G3 No watermark | **UNKNOWN / NOT TESTED.** Vendor claim: "no watermark" and "watermark-free MP4". No downloaded file was inspected. | **FAIL (official).** "a small 'MADE WITH / zsky.ai' wordmark plate on free-tier output". ToS §6.4 also forbids removing visible or invisible marks. | **UNKNOWN / NOT TESTED** (moot because G4 fails). |
| G4 Commercial rights (free tier) | **CONDITIONAL / UNKNOWN.** ToS §4.3 grants ownership and commercial use, "subject to … the terms of the model that made them" (§5). The model licences are unverified. The AUP forbids reselling free generations as a paid service. | **PASS on paper (official).** ToS §5.2: "Free tier outputs are permitted for personal and commercial use". There is no IP indemnity. | **FAIL (official).** "Videos made on a paid plan may be used commercially." Pricing FAQ: commercial use is "Yes, on any paid plan". |
| G5 Practical output | **UNKNOWN / NOT TESTED.** Vendor claim: LTX at 720p; H3 at 480p up to 15 s or 720p up to 5 s; 16:9, 9:16, 1:1 and 4:3. | **UNKNOWN / NOT TESTED.** Pricing data suggests free video is 720p. 1080p requires Pro. | **UNKNOWN / NOT TESTED.** Free clips are 480p (lowest resolution). |
| G6 Philippines access | **UNKNOWN / NOT TESTED.** Checked from a US cloud session, not from the Philippines. | **UNKNOWN / NOT TESTED** | **UNKNOWN / NOT TESTED** |
| G7 Privacy | **Acceptable for synthetic assets (official).** Prompts, uploads and outputs are not used for training. Outputs are deleted after 48 h on free. Logs are kept about 30 days. Free models run on LoreMotion's own GPUs. Ads use Google and Digital Caramel cookies. Analytics (GA, PostHog) run for all visitors. | **FAIL for confidential use (official).** Perpetual irrevocable licence including training. Free outputs are public by default. Expired links may be repurposed for ZSky promotion. Acceptable only for disposable synthetic assets. | **Acceptable (official).** "We do not use them to train models or put them in public galleries." |
| G8 Repeatability | **UNKNOWN / NOT TESTED.** No API or automation is allowed (AUP), so the workflow must be manual. | **UNKNOWN / NOT TESTED.** Manual only. Free accounts can be deleted "with or without reason". | **UNKNOWN / NOT TESTED** |

**Pilot-eligibility (handover §5 rule):** none of the three is PILOT-ELIGIBLE on desk evidence alone. LoreMotion is the only one that can still become eligible. To get there it needs G3 (inspect a downloaded file), G6 (access from the Philippines) and a written G4 clarification.

## 4. Official evidence register (checked 2026-11-28)

| Provider | URL | Section / clause | Supports |
|---|---|---|---|
| LoreMotion | https://loremotion.com/pricing/ | Plans: "Free — unlimited LTX-Video 2.5 and MiniMax H3, no watermark, ad-supported. Premium models need credits." | G1, G2 and G3 vendor claims |
| LoreMotion | https://loremotion.com/generate/ | "Anonymous users get one free LTX or MiniMax H3 clip without signing in. Free accounts unlock unlimited LTX and H3 generations, a 48-hour video library" | G1, G5 vendor claims |
| LoreMotion | https://loremotion.com/terms/ (last updated 2026-10-29) | §1 operator is "an individual sole proprietor"; §4.3 Outputs are owned by the user, subject to model terms; §5 "We may add, change, re-route or remove models at any time"; §8 ads before free renders, never inside videos; §9 no guarantee of uptime, queue times or model availability; §12 liability capped at the greater of 12-month spend or USD 100; §15 Delaware law | G2, G4, operating risk |
| LoreMotion | https://loremotion.com/acceptable-use/ | Forbids bypassing "rate limits, or ad-display logic", scraping, automating the queue and multiple accounts; forbids "Resell free generations as a paid service to third parties" | G2, G4, G8 |
| LoreMotion | https://loremotion.com/privacy/ (last updated 2026-10-29) | No training on prompts, uploads or outputs; 48 h output retention (free); "Free models run on our own GPU servers"; ad and analytics cookies | G7 |
| ZSky AI | https://zsky.ai/terms.html (last updated 2026-10-06; ZSky LLC) | §3 no bots or automation, no free-tier backend use; free accounts deletable "with or without reason"; §4.1 user owns output; §4.2 perpetual, irrevocable, sublicensable licence including training; free outputs public by default; §5.2 free unlimited, commercial use allowed; §6.4 watermarks must not be removed; §11 AAA binding arbitration | G2, G3, G4, G7, G8 |
| ZSky AI | https://zsky.ai/pricing.html | FAQ: "a small 'MADE WITH / zsky.ai' wordmark plate on free-tier output (both videos and images)"; Pro ($19/mo): "No 'Made with zsky.ai' mark" | G3 FAIL |
| Movoa AI | https://movoa.ai/terms-of-service (last updated 2026-11-25) | "Videos made on a paid plan may be used commercially."; free lane is the lowest resolution, one job at a time per visitor, and may be changed or paused | G4 FAIL, G5 |
| Movoa AI | https://movoa.ai/pricing | FAQ: commercial use "Yes, on any paid plan"; free account makes "480p H3 clips with sound at no cost and no daily cap" | G4 FAIL, G5 |
| Lightricks | https://github.com/Lightricks/LTX-Video and https://github.com/Lightricks/LTX-2 (LICENSE files) | Repository code is Apache-2.0. The weights licence for the specific "LTX-Video 2.5" build LoreMotion serves was **not** identified. | G4 underlying licence: UNKNOWN |

## 5. Practical test log

**NOT TESTED.** No prompt was submitted and no file was generated, downloaded or inspected. The control prompt in handover §5 remains unexecuted for every candidate. AC-03 is therefore **not met** by this review and stays assigned to Upos/Fable.

## 6. Commercial-rights analysis

- **Provider terms vs model licence:** LoreMotion's grant explicitly defers to "the terms of the model that made them". The Lightricks GitHub code is Apache-2.0, but Lightricks has published some LTX weights under separate community licences. The identity and licence of the exact "LTX-Video 2.5" build are unverified. *(INFERENCE / UNKNOWN)*
- **Contradiction to resolve:** LoreMotion describes MiniMax H3 as one of the "open models we host on our own GPUs". Movoa says it sends H3 jobs to the model maker through API services, and describes H3 as "the model Hailuo AI runs". If H3 is not an open-weight model, LoreMotion's self-hosting claim and the governing output terms for H3 are uncertain. *(FACT — conflicting vendor statements; UNKNOWN)*
- **Client-work interpretation:** LoreMotion allows commercial use of outputs but forbids reselling free generations as a paid service. Using a clip inside a larger FDG deliverable is closer to permitted use. Selling "AI video generation" as the service itself is closer to the prohibition. Get written confirmation before relying on either reading. *(INFERENCE)*
- **No provider offers IP indemnity.** Copyright protection of purely AI-generated material may not be available. LoreMotion ToS §4.3 says so expressly. *(FACT — OFFICIAL SOURCE)*

## 7. Privacy / security analysis

- **LoreMotion:** no training use, short retention and self-hosted free models make it suitable for synthetic or cleared assets. Ad-tech and analytics tracking apply to whoever operates the browser. Do not upload customer or identifiable material.
- **ZSky:** the perpetual training licence plus public-by-default free outputs make it unsuitable for anything except disposable synthetic tests.
- **Movoa:** prompts go to third-party model APIs. It states there is no training and no public gallery.

## 8. Failures, limitations and untested items

1. No downloaded file was inspected for watermarks, end cards or metadata on any service (G3).
2. Access was not tested from the Philippines (G6). Pages were read from a US cloud session.
3. No practical repeatability, queue time or quality evidence (G5, G8).
4. The underlying model licences for LoreMotion's free models were not verified.
5. LoreMotion's full legal text renders only with JavaScript. A later silent edit would not be visible from the static summary. Terms can change; recheck on use.
6. Only the three named candidates were reviewed, as the handover directs. No broad catalogue sweep was done.

## 9. Best counterargument

LoreMotion may simply be the right answer as-is. Its terms are plain-language and generous: ownership, commercial use, no attribution and no training. The reseller clause plausibly targets people who wrap the generator as a service, not studios that use clips in their own work. Demanding written clarification could therefore be over-caution for a low-stakes social-content workflow. Against this: it is a single sole proprietor with a USD 100 liability cap, models it can remove at will, and an unverified model licence chain. For paid client deliverables, that is a dependency to keep behind a manual, replaceable step, not a foundation.

## 10. Next action (one bounded step)

**Upos (or the Founder), from the Philippines, generates three anonymous or free-account LoreMotion LTX-Video 2.5 clips with the §5 control prompt. Then inspect the downloaded MP4s (frames and metadata) for any mark.** This closes G3, G5, G6 and G8 at zero cost. Account creation needs Founder approval per handover §3. In parallel, and only with Founder approval because it is external communication, send one email to legal@loremotion.com. Ask: (a) whether using free-tier clips inside paid client deliverables breaches the "resell free generations" clause; and (b) which licence governs LTX-Video 2.5 and MiniMax H3 outputs.

## Wikilinks

- [[21_FDG_Multi_Collaborator_Intelligence_System/03_Engagements/FMCIS_CREATOR_STUDIO_FREE_VIDEO_GENERATION_EVALUATION_2026-11-19|FMCIS-CS-VID-001 parent handover]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/03_Engagements/README|FMCIS Engagements index]]
