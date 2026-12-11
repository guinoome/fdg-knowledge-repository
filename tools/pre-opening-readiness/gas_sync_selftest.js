// Runs the real google_sheets_sync.gs against in-memory stand-ins for SpreadsheetApp / DriveApp / etc.
const fs = require('fs');
function load(path, key, uuid) {
  const sheets = {}, props = {}; let fid = 0;
  const mkFolder = name => { const f = {name, id: 'F' + (++fid), files: [], folders: [],
    createFile(n, content, mime) { const blob = typeof n === 'object' ? n : {name: n, bytes: Buffer.from(content)}; const file = {getName: () => blob.name, getBlob: () => ({getDataAsString: () => blob.bytes.toString(), getBytes: () => blob.bytes}), setTrashed() { f.files = f.files.filter(x => x !== file); }}; f.files.push(file); return file; },
    getFiles() { const l = [...f.files]; return {hasNext: () => l.length > 0, next: () => l.shift()}; },
    getFilesByName(n) { const l = f.files.filter(x => x.getName() === n); return {hasNext: () => l.length > 0, next: () => l.shift()}; },
    getFoldersByName(n) { const l = f.folders.filter(x => x.name === n); return {hasNext: () => l.length > 0, next: () => l.shift()}; },
    createFolder(n) { const c = mkFolder(n); f.folders.push(c); return c; }, getId: () => f.id }; folders[f.id] = f; return f; };
  const folders = {};
  const mkSheet = name => { const sh = {name, data: [], clearContents() { sh.data = []; }, getLastRow: () => sh.data.length, appendRow(r) { sh.data.push(r); },
    getRange(r, c, h, w) { return {setValues(v) { sh.data = v; }, setFontWeight() {}}; }, setFrozenRows() {}}; return sh; };
  const g = {
    SpreadsheetApp: {getActiveSpreadsheet: () => ({getSheetByName: n => sheets[n], insertSheet: n => (sheets[n] = mkSheet(n))})},
    DriveApp: {getFolderById: id => { if (!folders[id]) throw new Error('gone'); return folders[id]; }, createFolder: n => mkFolder(n)},
    PropertiesService: {getScriptProperties: () => ({getProperty: k => props[k] || null, setProperty: (k, v) => { props[k] = v; }})},
    LockService: {getScriptLock: () => ({tryLock: () => true, releaseLock() {}})},
    Utilities: {base64Decode: s => Buffer.from(s, 'base64'), base64Encode: b => Buffer.from(b).toString('base64'), newBlob: (bytes, mime, name) => ({name, bytes: Buffer.from(bytes)}),
      getUuid: uuid || (() => require('crypto').randomUUID())},
    Logger: {log: m => { logs.push(String(m)); }},
    ContentService: {createTextOutput: t => ({text: t, setMimeType() { return this; }}), MimeType: {JSON: 'json'}},
  };
  const logs = [];
  let src = fs.readFileSync(path, 'utf8');
  if (key) src = src.replace("'CHANGE-ME-to-a-long-private-phrase'", JSON.stringify(key));  // legacy: key typed into the code
  const api = new Function(...Object.keys(g), src + '\nreturn {doPost, doGet, newSyncKey};')(...Object.values(g));
  return {post: body => JSON.parse(api.doPost({postData: {contents: body}}).text), get: () => JSON.parse(api.doGet().text),
          newSyncKey: api.newSyncKey, sheets, folders, props, logs};
};
module.exports = {load};

// ---- self-test: node gas_sync_selftest.js  (exit code 0 = pass)
if (require.main === module) {
  const assert = require('assert');
  const gs = load(require('path').join(__dirname, 'google_sheets_sync.gs'), 'k-123');
  const req = o => gs.post(JSON.stringify(o));
  assert.equal(req({key: 'bad', kind: 'pull'}).error, 'wrong sync key');
  assert.equal(req({key: 'k-123', kind: 'pull'}).state, null);
  const state = {cur: 'GS-AREA-X', areas: {'GS-AREA-X': {res: {}}}, punch: [{id: 'PL-0001', photos: ['IMG-abc1']}]};
  const tables = {Areas: [['area_id'], ['GS-AREA-X']], Results: [['note'], ['=cmd()'], ['+1'], ['plain']], Evil: [['x']]};
  const r = req({key: 'k-123', kind: 'state', saved: '2026-11-30T10:00:00.000Z', tables, state});
  assert.ok(r.ok); assert.deepEqual(r.photos, []);
  assert.deepEqual(gs.sheets.Results.data.map(x => x[0]), ['note', "'=cmd()", "'+1", 'plain']);  // formulas neutralised
  assert.ok(!gs.sheets.Evil, 'only known tabs are written');
  const jpg = 'data:image/jpeg;base64,' + Buffer.from('fakejpeg').toString('base64');
  assert.equal(req({key: 'k-123', kind: 'photos', photos: {'IMG-abc1': jpg, '../bad': jpg, 'IMG-png1': 'data:image/png;base64,AA'}}).saved, 1);
  assert.equal(req({key: 'k-123', kind: 'photos', photos: {'IMG-abc1': jpg}}).saved, 0);  // no duplicate
  assert.deepEqual(req({key: 'k-123', kind: 'state', saved: '2026-11-30T11:00:00.000Z', tables, state}).photos, ['IMG-abc1']);
  const pulled = req({key: 'k-123', kind: 'pull'});
  assert.equal(pulled.saved, '2026-11-30T11:00:00.000Z'); assert.deepEqual(pulled.state, state);
  assert.equal(req({key: 'k-123', kind: 'photo', id: 'IMG-abc1'}).data, jpg);
  assert.equal(req({key: 'k-123', kind: 'photo', id: 'x/../y'}).ok, false);
  for (let i = 0; i < 35; i++) req({key: 'k-123', kind: 'state', saved: `2026-12-01T00:00:${String(i).padStart(2, '0')}.000Z`, tables, state});
  const root = Object.values(gs.folders).find(f => f.name.startsWith('Grand'));
  assert.equal(root.files.length, 30, 'keeps the last 30 backups');
  assert.equal(gs.sheets.SyncLog.data.length, 1 + 37);

  // key generated by newSyncKey (current setup): no key yet -> refused; generated key works; rerun revokes the old one
  const fresh = load(require('path').join(__dirname, 'google_sheets_sync.gs'), null);
  const freq = o => fresh.post(JSON.stringify(o));
  assert.match(freq({key: 'CHANGE-ME-to-a-long-private-phrase', kind: 'pull'}).error, /no sync key yet/);
  assert.match(freq({key: '', kind: 'pull'}).error, /no sync key yet/);
  const k1 = fresh.newSyncKey();
  assert.match(k1, /^[0-9a-f]{4}(-[0-9a-f]{4}){5}$/, 'six groups of four hex characters');
  assert.ok(fresh.logs.some(l => l.includes(k1)), 'key shown in the execution log');
  assert.equal(freq({key: k1, kind: 'pull'}).ok, true);
  const k2 = fresh.newSyncKey();
  assert.notEqual(k1, k2);
  assert.equal(freq({key: k1, kind: 'pull'}).error, 'wrong sync key', 'old key revoked without redeploy');
  assert.equal(freq({key: k2, kind: 'pull'}).ok, true);
  // a generated key also overrides a key typed into the code
  const legacy = load(require('path').join(__dirname, 'google_sheets_sync.gs'), 'typed-key');
  assert.equal(legacy.post(JSON.stringify({key: 'typed-key', kind: 'pull'})).ok, true);
  const k3 = legacy.newSyncKey();
  assert.equal(legacy.post(JSON.stringify({key: 'typed-key', kind: 'pull'})).error, 'wrong sync key');
  assert.equal(legacy.post(JSON.stringify({key: k3, kind: 'pull'})).ok, true);
  assert.equal(fresh.get().app, 'gs-prepunch-sync');
  // a key pasted with stray spaces still works (the app and the live test trim it too)
  assert.equal(freq({key: `  ${k2} `, kind: 'pull'}).ok, true);
  // the key skips the UUID's fixed version (13th) and variant (17th) digits, so all 24 characters are random
  const fixed = load(require('path').join(__dirname, 'google_sheets_sync.gs'), null, () => '01234567-89ab-4cde-8f01-23456789abcd');
  assert.equal(fixed.newSyncKey(), '0123-4567-89ab-cdef-0123-4567');
  console.log('google_sheets_sync.gs self-test: PASS');
}
