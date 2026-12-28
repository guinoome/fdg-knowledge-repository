---
id: FEIS-MDE-RSCH-0001
title: Urcoursez Free MEP Course Benchmark and Evidence Register 2026-12-08
status: Research Source Capture / Additive Reference Only
classification: External Vendor Public Page — Marketing Claim Register
owner: FEIS Multidiscipline Engineering Intelligence
created: 2026-12-08
source_scope: Public landing page https://urcoursez.com/free-mep-course (tracking parameter stripped)
capture_date: 2026-12-08
change_policy: Additive only; no existing FDG knowledge removed; no engineering authority promoted
---

# FEIS-MDE-RSCH-0001 — Urcoursez Free MEP Course Benchmark and Evidence Register (2026-12-08)

## 1. Purpose and status

This register captures what the public Urcoursez "Free MEP Course" landing page states about its free offer, curriculum topics, lead-capture flow and legal signals, so that the FEIS Multidiscipline Engineering Intelligence branch has a dated, discipline-neutral reference against a current commercial MEP training offer. It extends — and does **not** replace — the earlier paid-package research in [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/URCOURSEZ_MEP_Public_Research_2026-10-13|URCOURSEZ_MEP_Public_Research_2026-10-13]] and the derived FDG proposal in [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/URCOURSEZ_MEP_FDG_Applicability_and_Validation_2026-10-13|URCOURSEZ_MEP_FDG_Applicability_and_Validation_2026-10-13]]. Those documents cover the paid `lp.urcoursez.com/*` packages (S1–S4) and the upsell page (S6); the free course at `urcoursez.com/free-mep-course` was only listed as S5 and not captured in detail at that time.

Nothing in this register is engineering authority. The underlying architecture rule still holds: per [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0000 - Multidiscipline Engineering Capability and Role Workbench Architecture|FEIS-MDE-0000]] and [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/00_Multidiscipline_Engineering_Intelligence_Master_Index|the MDE Master Index]], FDG does not create a new discipline operating system because a vendor curriculum names a profession. Technical adoption of anything below requires project-specific source validation and engineering review.

Evidence labels used throughout:

- **[observed]** stated on the captured public page.
- **[inferred]** reasoned conclusion from observed text; not stated by Urcoursez.
- **[unknown]** not visible on this page; would require another capture, login or paid-course access.

Urcoursez marketing text is a vendor claim, not an audited curriculum or verified competency outcome. Text below is paraphrased; no page body is reproduced beyond short identifying strings.

## 2. Capture method and limits

- **Source URL:** `https://urcoursez.com/free-mep-course` — the tracking parameter (`fbclid=…`) in the user-supplied link has been stripped from the canonical URL recorded here. [observed]
- **Access method:** two public HTTPS fetches of the landing page on 2026-12-08, the second a same-day re-verify with a cache-busting query parameter. Both returned HTTP 200, `text/html`, body-converted text approximately 6,563 characters. No account was created; no form submitted; no email provided; no WhatsApp number entered; no file downloaded; no paid course accessed. See §16 for the re-verify log. [observed]
- **Scope:** only the free-course landing page itself. The paid courses it references were **not** fetched for this register; those remain covered by the 2026-10-13 research above. The Arabic variant at `mepwiki.com/arabic-free-mep-course/` was linked from the page but not fetched here. [observed]
- **Not captured in this register:** the funnel platform, the email delivery pipeline, the paid-course video content, the actual free-lecture videos (gated behind the lead form), privacy policy text, terms text, any instructor bio, any testimonial, course assessments, certificate specimen, refund rules and backend architecture. All of those are [unknown] for this capture.
- **Freshness:** web landing pages change without notice. Re-capture before citing any figure or feature list.

## 3. Page identity and vendor

| Item | Value | Label |
|---|---|---|
| Site name | Urcoursez; footer reads "Urcoursez Academy — Zidan Inc." | [observed] |
| Legal entity | "Zidan Inc." appears only in the footer copyright line; no company registry number, address or country stated | [observed]; identity, jurisdiction and standing [unknown] |
| Page H1 | "Free MEP Course Online for Electrical, Mechanical & MEP Engineers" | [observed] |
| Browser title | "Free MEP Course For Electrical & Mechanical & MEP Engineers" | [observed] |
| Canonical URL recorded here | `https://urcoursez.com/free-mep-course` | [observed] |
| Author / instructor | Not shown in visible page body; `<meta property="og:author">` contains "Eng. Mohamed Zidan" (consistent with "Zidan Inc." in the footer) | [observed from markup]; credentials, qualifications and professional licensure [unknown] |
| Publication or last-updated date | Not stated on the page | [unknown] |
| Accreditation or certifying body | Not stated on the page | [unknown] |
| Address / jurisdiction | Not stated on the page | [unknown] |
| Privacy policy link / Terms link on this page | Not present in the extracted text | [unknown]; the page text may contain links a text extractor dropped |
| Hosted platform (now confirmed) | LeadConnector / GoHighLevel funnel. Confirming evidence: `stcdn.leadconnectorhq.com/_preview/B3QTh5xN.js` served as the main funnel-runtime script; `backend.leadconnectorhq.com` and `services.leadconnectorhq.com` present as `preconnect`/`dns-prefetch` targets (the form submit endpoint); `stcdn.leadconnectorhq.com/funnel/icon/favicon.ico` as the page favicon; `stcdn.leadconnectorhq.com/intl-tel-input/` loading the phone-input library; `images.leadconnectorhq.com` serving the hero image; and `assets.cdn.filesafe.space` (GHL's filestore) as the raw asset host | [observed from markup] |
| Traffic-source variants seen | Reached via two Facebook-flavoured link variants: a bare `fbclid=…` share and a `utm_source=facebook&utm_medium=page_link&fbclid=…` form | [observed]; [inferred] distribution spans both direct Facebook-page posts and shared/retargeted Facebook links |

## 4. Course offer, as advertised

- **What it is:** a free introductory "Mini" MEP course, positioned as a practical sampler of fundamentals across Mechanical, Electrical and Plumbing and adjacent systems. [observed]
- **Advertised lecture count:** the body text says "+14 MEP lectures full of Videos & Photos"; the FAQ repeats "14 lectures from our different paid Online MEP Courses"; the body list contains **10 topic bullets, not 14**. The page does not reconcile the gap. [observed; internal inconsistency]
- **Format:** video lectures plus photos, delivered online after email capture. [observed]
- **Language:** English with a separate Arabic landing at `https://mepwiki.com/arabic-free-mep-course/`. [observed]
- **Intended audience (named on the page):** electrical engineers, mechanical engineers, ICT engineers, MEP engineers, fresh graduates, technical-office engineers, site engineers, beginners, and working engineers who want a refresher. [observed]
- **Stated prerequisites:** none; FAQ says previous experience is not required. [observed]
- **Price / access terms:** free; FAQ says the offer "may expire at any time, so we recommend enrolling now" — an urgency device with no stated end date. [observed]
- **Certificate, graded assessments, downloadable resources:** none stated on this page. [unknown]
- **Refund terms, access duration, data-retention terms:** none stated. [unknown]
- **Stated purpose:** help beginners understand MEP; help working engineers refresh and connect systems; help undecided engineers choose a specialty among electrical, HVAC, plumbing, firefighting, BMS, BIM or coordination. [observed]

[inferred] The free course is a lead-generation sampler feeding into the paid Urcoursez MEP packages already covered in the 2026-10-13 research. It is not independent public-domain MEP training.

## 5. Advertised topic list (verbatim order)

The page lists these 10 topics as the free "Mini" selection, with no module numbering, no lesson titles, no durations and no descriptions per topic. [observed]

1. The Building Management System (BMS) Course
2. Revit MEP Course
3. Electrical Practical Installation Online Course
4. HVAC Online Course
5. Plumbing Online Course
6. Firefighting Online Course
7. Structured Cabling Online Course
8. Revit Architecture ("Revit Arch.") Online Course
9. AutoCAD Online Course
10. Microsoft Excel Online Course

- Chapter-level or lesson-level breakdown: [unknown].
- Per-lesson duration: [unknown].
- Which specific 14 lectures are included (vs. the 10 topic labels): [unknown].

## 6. Technical scope as implied by topic list

| Dimension | What the page implies | Label |
|---|---|---|
| MEP disciplines named | HVAC, electrical practical installation, plumbing, firefighting, structured cabling, BMS, BIM via Revit MEP and Revit Arch., general drafting via AutoCAD, spreadsheets via Excel | [observed, discipline labels only] |
| Standards / codes referenced | None (no ASHRAE, NFPA, NEC, IEEE, SMACNA, IPC, UPC or local code named on this page) | [observed] |
| Software taught (named) | Revit MEP, Revit Architecture, AutoCAD, Microsoft Excel | [observed] |
| Software taught (not mentioned, so not a free-course claim) | HAP, Trane Trace, Elite, McQuay Duct Sizer, Dialux, ETAP, SKM, Pipe Flow Expert, Bentley or any discipline simulator | [observed absence; [inferred] free sampler stays at introduction level] |
| Calculation methods or design procedures | None named on this page | [observed] |
| Jurisdictional focus | None stated; the page mentions engineers "across different countries" without naming a code family | [observed] |

[inferred] A free sampler at this scope can only cover vocabulary and system orientation; it cannot deliver code-compliant design method, jurisdiction-specific sizing or verified calculation procedure. FDG must not treat topic labels as equivalent to competency.

## 7. Verbatim headlines and section titles (short identifying strings)

Kept short for fair attribution; full prose is paraphrased above.

- "Free MEP Course Online for Electrical, Mechanical & MEP Engineers" (H1)
- "Our Mini Free MEP Course contains +14 MEP lectures full of Videos & Photos in the following topics:" (section lead-in to the topic list)
- "Frequently Asked Questions"
- "You can choose your Mini Free MEP Course in English or the Arabic Language"
- "Free MEP Course in English"
- "Get Now Free Access to Our Mini MEP Course"
- "All Rights Reserved to Urcoursez Academy — Zidan Inc." (footer)

FAQ questions, as displayed:

- "Is this Mini MEP course really free?"
- "How long is this free offer available?"
- "Is this Free MEP Course Good for Beginners?"
- "How many lectures in this free MEP Course?"
- "How will I access this free MEP Course?"
- "Do I need previous experience?"
- "Can this course help me decide which MEP specialty to follow?"
- "Why choose Urcoursez?"
- "What makes Urcoursez different?"

## 8. Lead-capture flow and data requested

The page carries a lead-capture widget. There is **no `<form>` element** in the DOM — the fields are plain inputs rendered by GoHighLevel's funnel runtime and submitted via JavaScript to the GHL backend (preconnected to `backend.leadconnectorhq.com`); no `action=` URL is exposed in markup. [observed from markup]

| Field | DOM shape | Attributes observed |
|---|---|---|
| Email | `<input type="email" id="email" name="email" placeholder="Email">` | Visual asterisk on page; **HTML `required` attribute not set** — validation is JS-side only |
| Full Name | `<input type="text" id="full_name" name="full_name" placeholder="Full Name">` | HTML `required` not set |
| Country | `<input type="text" id="country" name="country" placeholder="Country" autocomplete="off">` | **Plain text input, not a `<select>`** — corrects the earlier register's "dropdown" wording. The duplicate rendering noted in body-text extraction was label + input adjacency, not two controls |
| Phone (WhatsApp) | `<input type="tel" id="phone" name="phone" placeholder="Phone" autocomplete="off">` | Enhanced by `intl-tel-input` v17.0.12 + `libphonenumber-js` v1.12.41 loaded from `stcdn.leadconnectorhq.com` — provides country-flag picker and E.164 validation client-side |
| "Are You Engineer?" | Radio pair, option values `"Yes"` / `"No"`, DOM ids `Yes_PPgPKmogzhpRAJEz9FYA_0_formeNa3XN9ZGNL` / `No_…_1_…` | Radio inputs have **blank `name` attributes** — all radios on the page share `name=""`, which is a GoHighLevel peculiarity (grouping is handled by JS) |
| Designation | Radio group with seven options in order: Electrical Engineer, Mechanical Engineer, ICT Engineer, MEP Engineer, Not Engineer, Civil Engineer, Arch. Engineer (DOM id prefix `B6pU9REewe1fB9d9AEao`) | **Radio group, not a `<select>` dropdown** — corrects the earlier register wording. Visible after "Yes" is picked on the gating radio |
| Bot-detection | `<input type="hidden" id="cf-chl-widget-8xn2k_response" name="cf-turnstile-response">` with `challenges.cloudflare.com/turnstile/v0/api.js` loaded | **Cloudflare Turnstile widget** — gates submission against bots. Was invisible to body-text capture |

Form submit button text: "Yes! I need to access this Free Course" (`<button type="submit" class="btn btn-dark button-element">`). Two other `<button type="submit">` elements exist on the page: an "Expand/Collapse All" control on the FAQ, and a "Free MEP Course in English" button (id `button-TkKmkW90TRw_btn`) that likely scrolls or reveals the form. The Arabic-variant control is the only true `<a href>` on the page: `https://mepwiki.com/arabic-free-mep-course/` with `target="_blank" rel="noreferrer noopener"`. [observed from markup]

Enroll flow: after submitting, the user is told they will receive a password and course login link by email. [observed]

Paid upsell after the free sampler: not shown on this page; the page refers to "our different paid Online MEP Courses" but links none directly from the free page. [observed]; upsell sequence [unknown] — covered under the 2026-10-13 paid-package register.

## 9. Trust signals and legal gaps

On this page:

| Signal | Present? | Label |
|---|---|---|
| Company legal entity | "Zidan Inc." in footer only, no registry number | [observed]; verification [unknown] |
| Registered address | Absent | [unknown] |
| Country of operation | Absent (English and Arabic implied) | [unknown] |
| Accreditation body / certification body | Absent | [unknown] |
| Named instructor with bio / credentials | Body visible to a human: no bio, no credentials, no photo. `og:author` metadata contains "Eng. Mohamed Zidan" but this is a Facebook/SEO tag, not a human-facing byline | [observed]; credentials and licensure still [unknown] |
| Testimonials or named students | Absent on this page | [unknown] |
| Privacy policy link | Deep-pass confirmed: there is **no `<a href>` to a privacy policy anywhere on the page** (the entire page has exactly one outbound anchor, to the Arabic variant) | [observed from markup] |
| Terms link | Same — no terms anchor exists on the page | [observed from markup] |
| Refund policy | Absent (moot for a free sampler, but not stated for the referenced paid courses) | [unknown] |
| Data-handling statement for the WhatsApp/phone capture | Absent | [unknown] |
| Cookie banner / consent prompt | **None** — no cookie-banner or consent-prompt element exists in the DOM, yet the page loads Facebook Pixel, Google Analytics 4, Google Tag Manager, Google Ads conversion, TruConversion, ConvertBox and Cloudflare Insights unconditionally on first paint | [observed from markup]; see §17 for the full tracker list and the GDPR/UK PECR implication |

[inferred] The free page is optimized for conversion rather than for buyer due diligence. For FDG usage, the absence of a visible privacy policy on a page that collects phone + email + country + engineering designation is a material gap to note when considering any referral.

## 10. Internal inconsistencies and page defects to flag

- **Lecture count mismatch.** "+14 MEP lectures" in body and FAQ versus 10 topic bullets. The FAQ answer to "How many lectures in this free MEP Course?" confirms the number 14 at FAQ depth, so the mismatch is not just header hype but a stated discrepancy. [observed]
- **"How long is this free offer available?"** FAQ answers with an urgency device rather than a date. [observed]; [inferred] perpetual campaign urgency, not an actual deadline.
- **Earlier "Country dropdown appears twice" finding is wrong and is withdrawn.** The deep-pass markup read shows Country is a single `<input type="text">`, not a `<select>`. The duplicate rendering in body-text extraction was label-plus-input adjacency. [observed from markup]
- **Topic 2 ("Revit MEP Course") overlaps topic 8 ("Revit Arch.")** and topic 9 ("AutoCAD") in advertised scope; the page does not explain segmentation. [observed]
- **FAQ carries an "Expand/Collapse All" control.** Confirmed in markup as a `<button class="expand-collapse-all-button">`; FAQ answers are present in the DOM regardless of visibility. [observed from markup]
- **Designation radio-group option order.** "Electrical Engineer, Mechanical Engineer, ICT Engineer, MEP Engineer, Not Engineer, Civil Engineer, Arch. Engineer" — ICT and generic "MEP" appear ranked above Civil and Architectural. [observed]; [inferred] conversion-optimized ordering toward the target MEP persona, with "Not Engineer" sandwiched between target and non-target options.
- **Broken `<link rel="canonical">`.** The canonical href is literally a URL-encoded HTML tag: `https://urcoursez.com/%3Clink%20rel=%22canonical%22%20href=%22https://urcoursez.com/free-mep-course%22%20/%3E` (decodes to `https://urcoursez.com/<link rel="canonical" href="https://urcoursez.com/free-mep-course" />`). Someone pasted the whole `<link>` tag into the funnel builder's canonical field instead of just the URL. Search engines will see the canonical as a non-existent URL on the same host. [observed from markup — real SEO defect]
- **No structured data (JSON-LD) at all.** `<script type="application/ld+json">` elements: zero. No Course, no Organization, no FAQPage, no VideoObject. The visible FAQ is not marked up for FAQ rich-result eligibility. [observed from markup]
- **Keyword-stuffed `og:keywords`.** A non-standard `meta property="og:keywords"` tag crams 12 variant phrases ("free mep course", "electrical engineer", "MEP course for mechanical engineers" etc.) separated by newlines — the kind of 2010s-era keyword tactic search engines ignore. [observed from markup]
- **No cookie banner despite an aggressive tracking stack.** Facebook Pixel `688286802058883`, Google Analytics 4 `G-FDCMR6SFGE`, Google Tag Manager `GTM-KWH669GS`, Google Ads conversion `432121754`, TruConversion site `41296`, ConvertBox `0902102ab1aded5459a7`, Cloudflare Insights RUM beacon — all loaded on first paint with no consent gate. For EU/UK visitors this is a GDPR + ePrivacy/PECR compliance risk; for California visitors a CCPA/CPRA notice-and-opt-out gap. [observed from markup]

## 11. External links present on this page

The deep-pass markup read enumerated every `<a href>` on the page.

- **Outbound anchors (hyperlinks the user can click):** exactly one — `https://mepwiki.com/arabic-free-mep-course/` to the Arabic variant, with `target="_blank" rel="noreferrer noopener"`. [observed from markup]
- **Everything else is zero:** no social-media links (no Facebook page link despite a Facebook Pixel firing, no YouTube, no LinkedIn, no Instagram, no TikTok, no Telegram, no WhatsApp deep-link), no `mailto:`, no `tel:`, no privacy-policy anchor, no terms anchor, no blog anchor, no paid-course anchor, no community-group anchor. [observed from markup]
- **Resource URLs the browser loads (not clickable navigation):** the hero image at `images.leadconnectorhq.com/...` (served from `assets.cdn.filesafe.space/yd8KI24ZiNUJlqHHFnKJ/media/677a3eec6419fd07e694afc7.png`); the favicon at `stcdn.leadconnectorhq.com/funnel/icon/favicon.ico`; the GoHighLevel funnel runtime at `stcdn.leadconnectorhq.com/_preview/B3QTh5xN.js`; the tracker stack enumerated in §17. [observed from markup]

[inferred] The absence of **any** navigation on a landing page of this length is deliberate funnel design: the only paths forward are the lead form, the Arabic-variant link, or the browser's back button. No way off the page without converting.

## 12. Cross-reference to the 2026-10-13 paid-package research

The 2026-10-13 register identified S1–S6 across the paid `lp.urcoursez.com/mep-en-pkg-*`, `lp.urcoursez.com/lto-bms-eng-deal`, `lp.urcoursez.com/mep-ms-eng` and the `enroll.urcoursez.com/.../upsell` pages. It recorded, among other claims:

- 510+ advertised lectures and completion certificates [observed by that register; audited inventory [unknown]]
- BMS curriculum covering field devices, DDC panels, protocols, graphics and sequences
- Editable method-statement downloads advertised as a separate paid product
- Lifetime-access wording conditioned on a valid subscription — an ambiguity the 2026-10-13 register flagged

This 2026-12-08 free-course register is **consistent** with that earlier picture: the free sampler carries the same topic surface (BMS, Revit MEP, electrical installation, HVAC, plumbing, firefighting, structured cabling, Revit Arch., AutoCAD, Excel) that the paid packages advertise in depth. It confirms the free → paid funnel pattern but adds no new engineering authority.

## 13. What FDG may ethically reuse from this capture

Nothing on the Urcoursez pages is adopted as engineering rule. Per [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0002 - Common Engineering Practice Workflow and Task Pack Standard|FEIS-MDE-0002]] and [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0001 - Architecture Civil MEPF Auxiliary Capability Map|FEIS-MDE-0001]] the capability map already covers these disciplines without creating new modules.

Permissible reuse of this capture:

- As a dated reference for the public MEP-training market's minimum topic surface (what a free MEP sampler claims to teach in 2026).
- As evidence of lead-capture patterns FDG should **not** copy (phone collection without a visible privacy policy, perpetual urgency, lecture-count mismatch).
- As input to the backlog items U-01…U-09 proposed in the 2026-10-13 applicability document — unchanged by this capture.

Not permissible:

- Adopting topic labels or lesson titles as engineering authority.
- Treating a "completion certificate" claim (from the referenced paid courses) as assessed competence.
- Importing any Urcoursez course asset, image or wording into FDG content.

## 14. Change record and next-step guidance

- 2026-12-08 (first fetch, body-text) — initial register created from a single public HTTPS fetch of `urcoursez.com/free-mep-course` via the `fbclid=…` variant. No form submitted, no account created, no engineering rule promoted, no application built.
- 2026-12-08 (same-day re-verify, body-text) — second fetch via the `utm_source=facebook&utm_medium=page_link&fbclid=…` variant with a cache-busting parameter. Confirmed no change to body content; added the dropdown-order observation, the FAQ Expand/Collapse control note, and the dual Facebook traffic-variant finding. Details in §16.
- 2026-12-08 (deep pass, browser pane) — rendered the page in the built-in browser pane and read the DOM directly via JavaScript. Resolved every markup-level gap listed in §15: meta tags, Open Graph, canonical, favicon, every `<a href>`, every `<input>` and `<select>`, every `<script src>`, `linkRel` entries, and the `dataLayer`/`fbq` runtime state. New findings catalogued in §17; the Country/designation/form corrections and SEO/compliance defects were back-ported into §3, §8, §9 and §10. No form submitted, no interaction with Cloudflare Turnstile, no tracker opted into, no account created.
- Supersedes nothing. Extends [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/URCOURSEZ_MEP_Public_Research_2026-10-13|URCOURSEZ_MEP_Public_Research_2026-10-13]] by adding the free-page capture that was left as S5 in that register's source table.
- Next capture only if a project need justifies it (e.g. a demand to compare FDG's own engineer-onboarding materials against Urcoursez's paid tracks). The Arabic variant and the paid-upsell page remain uncaptured.
- Do not create a demo request, email signup or WhatsApp capture at Urcoursez without Francis's explicit authorization.

## 15. Known capture-method limits (largely resolved by §17)

Body-text extraction (what both 2026-12-08 fetches used) could not see markup-level details. The 2026-12-08 deep pass in §17 resolved most of them by rendering the page in a browser and reading the DOM. Residual limits that remain [unknown] after all three passes:

- **Server-side only values.** The thank-you redirect after form submit and the exact backend endpoint used by GoHighLevel's `backend.leadconnectorhq.com` submit (preconnect is observed, but the POST URL is set at submit time, not in page markup). Would require submitting the form, which this register does not do.
- **Private assets.** Lesson content behind email capture; the referenced paid Urcoursez courses; the Arabic variant at `mepwiki.com/arabic-free-mep-course/`; the ConvertBox popup copy (`ConvertBox` is loaded and marked `visible: true` in the DOM but its inner opt-in offer was not read).
- **Lifecycle unknowns.** Any CSP / COOP / COEP / HSTS response headers; `Last-Modified` and `ETag` headers; ASN of the origin server; TLS certificate chain.

None of these blocks the usefulness of this register. Address them only if a future project need surfaces.

## 16. Second-pass verification log (2026-12-08 same-day re-fetch)

- **Trigger.** Francis asked for a re-fetch after the register was pushed to confirm nothing had changed since the first pull.
- **URL used.** The same canonical `https://urcoursez.com/free-mep-course`, reached via the `utm_source=facebook&utm_medium=page_link&fbclid=…` variant with a `_cb=` cache-buster appended by the fetch agent.
- **Result.** HTTP 200, body-converted text size approximately 6,563 characters — identical to the first fetch. All ten topic bullets, all nine FAQ questions, the single Arabic-variant outbound link and the LeadConnector image host match the first capture. No new visible copy and no removed copy were detected.
- **New observations added to the register from this pass.** (a) the designation-dropdown option order and its conversion-optimization reading; (b) the FAQ Expand/Collapse control; (c) the dual Facebook link-variant finding; (d) the §15 enumeration of what body-text extraction cannot see.
- **No action taken.** No form submitted, no account created, no paid course accessed, no email captured, no identifier shared.
- **Honest statement.** "No content change detected since the first pull on 2026-12-08" — scoped to body-visible text only. Markup-level change (new pixel, new hidden field, new JSON-LD) could have occurred and would not be visible to this capture method. §15 lists what would need a richer pass.

## 17. Deep-pass markup findings (browser-pane, 2026-12-08)

The page was rendered in the built-in browser pane and the DOM was read directly via JavaScript. No form was submitted, no Turnstile challenge solved, no tracker opted into. All findings here are [observed from markup] unless flagged otherwise.

### 17.1 Metadata and SEO

| Element | Value | Note |
|---|---|---|
| `<title>` | "Free MEP Course For Electrical & Mechanical & MEP Engineers" | — |
| `meta name="description"` | A single-sentence promise of a free MEP course covering BMS, HVAC, plumbing, Revit MEP, electrical installation and AutoCAD, in English or Arabic | 158 characters, within typical SERP display range |
| `html lang` | `en` | Correct for the English page |
| `og:type` | `website` | **Should be `article` or a Schema.org Course** for a course landing; `website` is the funnel-builder default |
| `og:title`, `og:description` | Mirror of `<title>` and meta description | — |
| `og:author` | "Eng. Mohamed Zidan" | **New fact**: instructor identity absent from the visible page but encoded in Open Graph; "Zidan Inc." in the footer is Eng. Mohamed Zidan's company |
| `og:image` / `twitter:image` | `https://assets.cdn.filesafe.space/yd8KI24ZiNUJlqHHFnKJ/media/677a3eec6419fd07e694afc7.png` | Served through GoHighLevel's filestore |
| `og:keywords` (non-standard) | 12 variant keyword phrases newline-separated | Keyword-stuffing; search engines ignore the tag |
| `twitter:card` | `summary_large_image` | Correct choice |
| `<link rel="canonical">` | `https://urcoursez.com/%3Clink%20rel=%22canonical%22%20href=%22https://urcoursez.com/free-mep-course%22%20/%3E` — decodes to a URL containing a literal `<link>` tag | **Broken.** A whole HTML tag was pasted into the canonical URL field. Impacts SEO: Google will see a canonical pointing to a non-existent URL on the same host, likely ignore it and may choose a different URL as canonical |
| `<script type="application/ld+json">` | Zero present | **No structured data.** A Course / FAQPage / Organization schema would be low-cost rich-result wins and would normally be table stakes for an educational funnel |
| Favicon | `stcdn.leadconnectorhq.com/funnel/icon/favicon.ico` — GoHighLevel's default | No brand favicon configured |

### 17.2 Hosting platform and asset delivery

- **Platform confirmed as GoHighLevel / LeadConnector.** The funnel runtime `stcdn.leadconnectorhq.com/_preview/B3QTh5xN.js`, the preconnect to `backend.leadconnectorhq.com` (where the submit POST goes) and `services.leadconnectorhq.com`, the favicon from `stcdn.leadconnectorhq.com/funnel/icon/favicon.ico`, the GHL filestore `assets.cdn.filesafe.space` and the GHL image CDN `images.leadconnectorhq.com` all point to the same platform. The earlier register's "[inferred] funnel platform family" is now [observed].
- **Typography stack:** Google Fonts (Montserrat, Lato, Roboto in weights 100–900 incl. italics) and Bunny Fonts (Inter, Roboto) loaded in parallel. Loading both the Google-Fonts URL and the Bunny-Fonts URL for the same family is redundant and still leaks visitor IP to Google Fonts; swapping to Bunny-only would be a quick privacy win if the vendor cared.
- **Brand colors** (sampled from the CTA button palette): primary red `rgb(233, 61, 61)` (approx `#E93D3D`) and accent green `rgb(24, 189, 91)` (approx `#18BD5B`). [observed from computed styles]
- **Phone input library:** `intl-tel-input` v17.0.12 + `libphonenumber-js` v1.12.41, both from GoHighLevel's CDN. Provides country-flag picker and E.164 validation on the client; also enables silent IP-geolocation of the visitor for default country selection.
- **Polyfills:** `polyfill-fastly.io/v3/polyfill.min.js` — Fastly's safe mirror of the original `polyfill.io` (the latter was taken over and briefly served malware in mid-2024; `polyfill-fastly.io` is the clean replacement, so this is fine).

### 17.3 Form widget internals

Summarized in §8's updated table. Key additions:

- **No `<form>` element exists.** Fields render as loose inputs; a JavaScript submit handler collects values and POSTs to `backend.leadconnectorhq.com`. HTML-level `required` is **not** set on Email, Full Name, Country or Phone — client-side JS alone enforces required validation.
- **Country is a text input, not a select.** This changes the privacy profile: any free-form string the visitor types is submitted (including typos, abbreviations or junk values), whereas a select would constrain the domain.
- **Designation is a radio group of seven options with `name=""`** — the empty `name` attribute means standard HTML radio-group semantics (one-choice enforcement by name) do not apply at the markup level; GoHighLevel's JS manages exclusivity.
- **Bot gate:** Cloudflare Turnstile, hidden input `cf-turnstile-response` with widget id `cf-chl-widget-8xn2k`. Challenge script: `challenges.cloudflare.com/turnstile/v0/api.js`.

### 17.4 Analytics, pixels and session-recording (loaded on first paint, no consent gate)

| Vendor / purpose | Identifier observed | Loaded from |
|---|---|---|
| Facebook Pixel (ad attribution + retargeting) | **`688286802058883`** | `connect.facebook.net/signals/config/688286802058883` plus `connect.facebook.net/en_US/fbevents.js`; `window.fbq` present at runtime |
| Google Analytics 4 (behaviour analytics) | **`G-FDCMR6SFGE`** | `googletagmanager.com/gtag/js?id=G-FDCMR6SFGE` |
| Google Tag Manager (tag container) | **`GTM-KWH669GS`** | `googletagmanager.com/gtm.js?id=GTM-KWH669GS`; `<noscript>` `iframe` fallback to `googletagmanager.com/ns.html?id=GTM-KWH669GS`; `window.dataLayer` has already recorded 3 events at page load |
| Google Ads conversion / view-through | **`432121754`** | `googleads.g.doubleclick.net/pagead/viewthroughconversion/432121754` |
| TruConversion (heatmaps + session recording) | **site `41296`**, script id `575ad` | `app.truconversion.com/ti-js/41296/575ad.js` |
| ConvertBox (opt-in popups / banners) | **`0902102ab1aded5459a7`** | `cdn.convertbox.com/convertbox/js/embed.js` and `embed-core.js?id=0902102ab1aded5459a7`; a ConvertBox element is marked `visible: true` in the DOM — its inner copy was not read |
| Cloudflare Insights (RUM beacon) | beacon id `vce701823e78c4301a35b7e07294d87301792088814092` | `static.cloudflareinsights.com/beacon.min.js` |
| Builder preview pixel | — | `storage.googleapis.com/builder-preview/iframe/pixel.js` (GoHighLevel's own internal pixel) |

**Compliance implication.** A page that collects identified phone, email, country and professional designation while loading seven third-party trackers on first paint — with no cookie banner, no consent-mode gate, no visible privacy policy and no terms link — is at material risk against GDPR (consent must precede non-essential cookies), ePrivacy / PECR (UK), CCPA/CPRA (CA notice-and-opt-out), and sector rules in Egypt's Personal Data Protection Law (if that is the controller's jurisdiction, which is [unknown]). This is recorded as external observation, not legal advice.

### 17.5 What this means for the register's earlier findings

- **Confirms** the LeadConnector/GoHighLevel platform family (was [inferred], now [observed]).
- **Confirms** the body-text "Expand/Collapse All" observation as a real control.
- **Reveals** the instructor's name (Eng. Mohamed Zidan) — a datum the human-visible page withholds.
- **Corrects** two field-shape errors in the earlier register: Country is a text input not a select; designation is a radio group not a select. The §8 table now reflects reality.
- **Adds** the SEO defects (broken canonical, no JSON-LD, keyword-stuffed `og:keywords`) and the privacy/compliance defects (no cookie banner, no privacy or terms anchor, seven trackers loaded unconditionally).
- **Does not change** the engineering-authority conclusion: nothing in any markup makes this course an adoptable technical source. The FDG MDE architecture rule stands — no new discipline operating system because a vendor curriculum lists disciplines.

## 18. Connected knowledge

- [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/00_Multidiscipline_Engineering_Intelligence_Master_Index|MDE Master Index]]
- [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0000 - Multidiscipline Engineering Capability and Role Workbench Architecture|FEIS-MDE-0000 — MDE Architecture]]
- [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0001 - Architecture Civil MEPF Auxiliary Capability Map|FEIS-MDE-0001 — Architecture, Civil, MEPF & Auxiliary Capability Map]]
- [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/FEIS-MDE-0002 - Common Engineering Practice Workflow and Task Pack Standard|FEIS-MDE-0002 — Common Task Pack Standard]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/URCOURSEZ_MEP_Public_Research_2026-10-13|Urcoursez paid-package public research (2026-10-13)]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FREIS/URCOURSEZ_MEP_FDG_Applicability_and_Validation_2026-10-13|Urcoursez FDG applicability and validation proposal (2026-10-13)]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/05_Multidiscipline_Engineering_Intelligence/00_Multidiscipline_Engineering_Intelligence_Master_Index|MDE Master Index]] → this document
