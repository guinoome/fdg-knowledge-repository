/**
 * Grand Summit pre-punchlist app: Google Sheets backup endpoint (Google Apps Script).
 *
 * Paste this whole file into a NEW Google Sheet: Extensions > Apps Script, replace the code, save.
 * 1. Choose the function newSyncKey in the toolbar and press Run. Allow the permissions Google asks for.
 *    The execution log shows the sync key (six groups of four characters). The app sends it with every request.
 * 2. Deploy > New deployment > type "Web app": Execute as "Me", Who has access "Anyone". Copy the /exec URL.
 * 3. In the app, Backup tab: paste the URL and the sync key, tick "Sync automatically", tap Sync now.
 * To revoke every phone at once (lost phone, someone leaves): run newSyncKey again. No redeploy needed;
 * the old key stops working immediately. Give the new key to the phones that should keep syncing.
 *
 * What it writes (all in the owner's Google account):
 *   - tabs Areas, Results, Punchlist, Remarks, RoomTypes (replaced on every sync) and SyncLog (appended);
 *   - a Drive folder "Grand Summit pre-punchlist backups" with one full JSON backup per sync (last 30 kept)
 *     and every photo as IMG-....jpg (never deleted by the app).
 * Anyone who has the URL AND the key can write and read these backups: keep both private.
 * Source: github.com/guinoome/fdg-knowledge-repository tools/pre-opening-readiness/google_sheets_sync.gs
 */
// Older setups typed a key here instead. It still works when no key has been generated, but every change
// to it needs a new deployment version. A key made by newSyncKey always takes precedence.
const SYNC_KEY = 'CHANGE-ME-to-a-long-private-phrase';
const KEEP_BACKUPS = 30;
const TABS = ['Areas', 'Results', 'Punchlist', 'Remarks', 'RoomTypes'];

/** Run once from the editor to create the sync key; run again to replace it (all phones need the new key). */
function newSyncKey() {
  // a version-4 UUID has 32 hex digits, 30 of them random (digit 13 is the version, digit 17 the variant): use those
  const h = Utilities.getUuid().replace(/-/g, '').toLowerCase();
  const key = (h.slice(0, 12) + h.slice(13, 16) + h.slice(17)).slice(0, 24).match(/.{4}/g).join('-');
  PropertiesService.getScriptProperties().setProperty('SYNC_KEY', key);
  Logger.log('Sync key for the app (keep it private): ' + key);
  return key;
}

function syncKey_() {
  const stored = PropertiesService.getScriptProperties().getProperty('SYNC_KEY');
  if (stored) return stored;
  return SYNC_KEY.indexOf('CHANGE-ME') === 0 ? '' : SYNC_KEY;
}

function doPost(e) {
  let body;
  try { body = JSON.parse(e.postData.contents); } catch (err) { return out_({ok: false, error: 'bad request'}); }
  const key = syncKey_();
  if (!key) return out_({ok: false, error: 'no sync key yet: run newSyncKey in the script editor'});
  if (!body || String(body.key || '').trim() !== key) return out_({ok: false, error: 'wrong sync key'});
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(25000)) return out_({ok: false, error: 'busy, try again'});
  try {
    if (body.kind === 'state') return out_(saveState_(body));
    if (body.kind === 'photos') return out_(savePhotos_(body.photos || {}));
    if (body.kind === 'pull') return out_(pull_());
    if (body.kind === 'photo') return out_(photo_(String(body.id || '')));
    return out_({ok: false, error: 'unknown request'});
  } catch (err) {
    return out_({ok: false, error: String(err && err.message || err).slice(0, 200)});
  } finally {
    lock.releaseLock();
  }
}

function doGet() { return out_({ok: true, app: 'gs-prepunch-sync', note: 'Working. The app talks to this URL by POST.'}); }

function saveState_(body) {
  if (!body.state || typeof body.state !== 'object' || !body.state.areas) throw new Error('no app data in request');
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const tables = body.tables || {};
  TABS.forEach(function (name) {
    const rows = Array.isArray(tables[name]) ? tables[name] : [];
    const sh = ss.getSheetByName(name) || ss.insertSheet(name);
    sh.clearContents();
    if (!rows.length) return;
    const width = Math.max.apply(null, rows.map(function (r) { return r.length; }));
    const values = rows.map(function (r) {
      const out = [];
      for (let i = 0; i < width; i++) out.push(cell_(r[i]));
      return out;
    });
    sh.getRange(1, 1, values.length, width).setValues(values);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, width).setFontWeight('bold');
  });
  const saved = String(body.saved || new Date().toISOString());
  const folder = folder_();
  folder.createFile('backup-' + saved.replace(/[:.]/g, '-') + '.json',
    JSON.stringify({app: 'gs-prepunch', v: 3, saved: saved, state: body.state}), 'application/json');
  const backups = files_(folder, /^backup-.*\.json$/).sort(function (a, b) { return a.getName() < b.getName() ? 1 : -1; });
  backups.slice(KEEP_BACKUPS).forEach(function (f) { f.setTrashed(true); });
  const log = ss.getSheetByName('SyncLog') || ss.insertSheet('SyncLog');
  if (!log.getLastRow()) log.appendRow(['synced_at', 'device', 'areas', 'punch_items']);
  log.appendRow([new Date(), cell_(body.device), Object.keys(body.state.areas).length, (body.state.punch || []).length]);
  return {ok: true, photos: files_(photoFolder_(), /^IMG-[A-Za-z0-9-]+\.jpg$/).map(function (f) { return f.getName().slice(0, -4); })};
}

function savePhotos_(photos) {
  const folder = photoFolder_();
  let n = 0;
  Object.keys(photos).forEach(function (id) {
    const data = String(photos[id] || '');
    if (!/^IMG-[A-Za-z0-9-]{4,40}$/.test(id) || data.indexOf('data:image/jpeg;base64,') !== 0 || data.length > 8e6) return;
    if (folder.getFilesByName(id + '.jpg').hasNext()) return;
    folder.createFile(Utilities.newBlob(Utilities.base64Decode(data.split(',')[1]), 'image/jpeg', id + '.jpg'));
    n++;
  });
  return {ok: true, saved: n};
}

function pull_() {
  const latest = files_(folder_(), /^backup-.*\.json$/).sort(function (a, b) { return a.getName() < b.getName() ? 1 : -1; })[0];
  if (!latest) return {ok: true, state: null};
  const j = JSON.parse(latest.getBlob().getDataAsString());
  return {ok: true, saved: j.saved, state: j.state};
}

function photo_(id) {
  if (!/^IMG-[A-Za-z0-9-]{4,40}$/.test(id)) return {ok: false, error: 'bad photo id'};
  const it = photoFolder_().getFilesByName(id + '.jpg');
  if (!it.hasNext()) return {ok: true, data: null};
  return {ok: true, data: 'data:image/jpeg;base64,' + Utilities.base64Encode(it.next().getBlob().getBytes())};
}

// text that a spreadsheet would run as a formula is stored as plain text
function cell_(v) {
  if (v === null || v === undefined) return '';
  if (typeof v === 'number' || typeof v === 'boolean') return v;
  let s = String(v).slice(0, 49000);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function folder_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('FOLDER_ID');
  if (id) { try { return DriveApp.getFolderById(id); } catch (err) { /* recreated below */ } }
  const f = DriveApp.createFolder('Grand Summit pre-punchlist backups');
  props.setProperty('FOLDER_ID', f.getId());
  return f;
}

function photoFolder_() {
  const parent = folder_();
  const it = parent.getFoldersByName('photos');
  return it.hasNext() ? it.next() : parent.createFolder('photos');
}

function files_(folder, re) {
  const out = [];
  const it = folder.getFiles();
  while (it.hasNext()) { const f = it.next(); if (re.test(f.getName())) out.push(f); }
  return out;
}

function out_(obj) { return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON); }
