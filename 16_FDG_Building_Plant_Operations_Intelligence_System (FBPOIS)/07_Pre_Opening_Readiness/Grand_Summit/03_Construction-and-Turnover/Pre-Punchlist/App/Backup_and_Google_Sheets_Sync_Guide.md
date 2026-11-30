# Grand Summit app — backup and Google Sheets sync (no data loss)

The app keeps all inspection work on the phone so it works with no signal. Three layers protect that work. Use all three.

| Layer | What it protects against | Holds photos | Effort |
|---|---|---|---|
| 1. Copies on this device | A wrong tap: cleared area, bad restore, wrong edit | Yes (photos stay on the phone) | None: automatic, last 20 copies |
| 2. Backup file + spreadsheet (.xlsx) | Phone lost, browser data cleared | Backup file: yes. Spreadsheet: no (photo IDs only) | One tap; send the file to the project team or save to Drive |
| 3. Google Sheets sync | Everything above, without anyone remembering | Yes, to a Drive folder | 10-minute setup once, then automatic when online |

A red dot on the **Backup** tab means changes have not left the phone for more than a day.

## 1. Copies on this device

Taken automatically every 10 minutes while you work, when you leave the app, and before any restore or "Start empty". Backup tab → *Copies on this device* → **Restore** (tap twice). Restoring first saves a copy of the current state, so a restore can itself be undone.

## 2. Files you keep

- **Save backup file** (`grand-summit-prepunch-backup-<date-time>.json`): everything including photos. *Restore from backup file* puts the app back exactly.
- **Save spreadsheet (.xlsx)**: tabs *Areas, Results, Punchlist, Remarks, RoomTypes*. Opens in Excel, LibreOffice and Google Sheets (File → Import). For reading and reports; restore always uses the backup file or Google.

## 3. Google Sheets sync — one-time setup (owner of the Google account)

1. Create a new Google Sheet, e.g. *Grand Summit pre-punchlist sync*.
2. **Extensions → Apps Script**. Delete the sample code and paste all of [`google_sheets_sync.gs`](../../../../../../tools/pre-opening-readiness/google_sheets_sync.gs). Save.
3. In the toolbar choose the function **newSyncKey** and press **Run**. Google asks for permissions the first time (Sheets and Drive, your own account only). It warns that the app is not verified: this is your own script, so choose *Advanced → Go to … (unsafe)* and allow. The **Execution log** shows the sync key, six groups of four characters. Copy it.
4. **Deploy → New deployment → Web app**. Execute as: **Me**. Who has access: **Anyone**. Deploy. Copy the **Web app URL** ending in `/exec`.
5. On each phone or laptop: open the app → **Backup** → paste the URL and the sync key → tick **Sync automatically when online** → **Sync now**. The message shows how many areas, punch items and photos were sent.

**Revoking access** (phone lost, someone leaves): run **newSyncKey** again. The old key stops working at once, with no redeploy. Enter the new key on the phones that should keep syncing.

**Live test before first use** (optional, recommended): make a second sheet the same way, e.g. *… sync (TEST)*, and run the contract test against it from a laptop with the repository. Put the URL and key in a text file **outside** the repository, as two lines `URL=…` and `KEY=…`:

```
python tools/pre-opening-readiness/gas_live_test.py --config <path outside the repository>
```

It sends the same requests the app sends and checks 13 answers: key handling, bad input, formula-safe tabs, photos to Drive without duplicates, restore of the latest backup, and photo download. It refuses to run against a sheet that already holds real inspection data. Then check the four items it lists in the sheet and Drive folder.

What appears in Google:

- Tabs *Areas, Results, Punchlist, Remarks, RoomTypes* (rewritten on each sync) and *SyncLog* (one line per sync, with device).
- Drive folder *Grand Summit pre-punchlist backups*: a full backup per sync (last 30 kept) and `photos/IMG-….jpg` (never deleted by the app).

Offline: changes wait on the phone; the app syncs 20 seconds after the last change while online, and as soon as the signal returns. **Restore from Google** (tap twice) loads the latest full backup and downloads any missing photos; the phone's current state is kept as a copy first.

## Rules and limits

- Anyone with **both** the URL and the key can read and overwrite the backups. Keep them out of chats, screenshots and the public repository. To revoke: run **newSyncKey** again (or archive the deployment). Older setups that typed the key into the script still work, but a generated key always takes precedence.
- Several phones syncing to one sheet: the tabs show the **last phone that synced**; each phone's full backup is kept in Drive and listed in *SyncLog*. Use one sheet per inspector, or one phone per area set, until a merge process is approved.
- The spreadsheet cells are written as text; anything that looks like a formula is stored as plain text.
- Inside the claude.ai preview link, files and Google sync are disabled by the viewer; use the offline HTML file (`Grand_Summit_Pre_Punchlist_App.html`) on the phone or laptop.

Verification so far:
- **Script logic:** `gas_sync_selftest.js` runs the real script against in-memory stand-ins for Google services, including key generation, revocation and the older typed-key setup.
- **Protocol (2026-12-01):** `gas_mock_server.js` serves the real script the way Google serves a web app (302 redirect to a one-time URL, CORS header, preflight refused).
  - The live test passes 13/13 against it, refuses an endpoint holding real data, and never prints the key (`test_gas_live.py`).
  - In a browser, the app built from a room list synced through it (5 areas, 1 photo). After the phone was wiped and its photos deleted, Restore from Google brought back the state and downloaded the photo.
- **Not yet done:** a run against a real Google account. Do the live test, or step 5 once on a test sheet, and check the tabs and Drive folder before relying on it.
