# FBPOIS pre-opening — install on Android (PWA)

Not an APK. The prototype runs as a **PWA**: Chrome installs it like an app,
it runs full-screen, works offline, and shows its own "update available"
pop-up when I push new code. No Play Store, no sideload, no re-install
when a version ships.

## One-time: switch on GitHub Pages

The committed workflow at
[.github/workflows/fbpois-prototype-pages.yml](../../../.github/workflows/fbpois-prototype-pages.yml)
deploys **only this prototype folder** to Pages — nothing else in the
repo goes public. To arm it:

1. GitHub → **Settings → Pages → Source: "GitHub Actions"**.
2. Push `main` (any change to this folder triggers the deploy).
3. First deploy finishes in ~1 min. The URL is:

   ```
   https://guinoome.github.io/fdg-knowledge-repository/
   ```

HTTPS is on by default. Chrome will offer **Install app** on that URL.

## Install on the phone

1. Open **Chrome on Android** → go to the URL above.
2. Chrome → `⋮` → **Install app** (or **Add to Home screen**).
3. App icon lands on the home screen; tap → full-screen app, no address bar.
4. Works offline from then on (service worker caches the shell).

> If Chrome shows **Add to Home Screen** instead of **Install app**, the
> manifest icons didn't register. Hard-refresh the page once from the
> browser menu (not from the installed app) and try again.

## How updates flow after that

I push → the GitHub Actions workflow deploys → within 60 s the app polls
`version.json`, sees a new stamp, and shows a toast:

> **Update available**
> `2026-12-26.1+a1b2c3f` — [ Later ] [ **Update** ]

Tapping Update:
1. Posts `skipWaiting` to the service worker.
2. Reloads once.
3. New shell + assets are live. Local state (people signed in, punchlists in
   progress, custom plant items I added via `+`) stays — it's in
   `localStorage`, which the SW swap does not touch.

Later just hides the toast. The poll keeps running; it'll offer again next time.

## How to comment on the prototype from the phone

Take a screenshot (power + volume-down), mark it up with the Android
Markup tool, paste it back into our chat with what's wrong. Everything
you see is addressable from the URL bar — the hash tells me exactly where
you were:

```
#!record/room-1801/duty-engineer/rooms
#!punchlist/punchlist-3/duty-engineer/rooms
#!floors/chief-engineer
```

Grab the hash from the browser if the "chrome" is hidden (it still shows
when you share).

## Nothing confidential leaves the phone

- The **repo is public**, so the prototype can be served over the open web
  without exposing real-site data. All data in the running app is
  **sample** — no real hotel name, dates, photos, drawings, permits,
  contracts, staff or contractor names anywhere (master prompt §9).
- `localStorage` is on the phone only. Nothing you tap, type into a
  punchlist note, or add via `+` leaves the device. I never see what you
  wrote in there unless you tell me.
- The service worker only caches same-origin assets. No third-party
  trackers, no analytics.

## Build an actual APK later (optional)

The PWA is enough to use the prototype as an Android app. If we later
want a real APK (Play Store listing, custom icon badge, deeper native
hooks) the usual route is:

- Bubblewrap CLI wraps the PWA URL as a Trusted Web Activity (TWA):
  `bubblewrap init --manifest=https://guinoome.github.io/fdg-knowledge-repository/manifest.webmanifest`
- Needs Android SDK + JDK on the workstation (not installed here per the
  P0 workstation install notes in `CLAUDE.md`).
- Updates inside the TWA still come from the PWA layer — same toast flow
  as above, so the "no re-install" promise holds.

Not worth doing until Francis says the PWA install isn't enough.
