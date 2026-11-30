// Runs the real google_sheets_sync.gs against in-memory stand-ins for SpreadsheetApp / DriveApp / etc.
const fs = require('fs');
function load(path, key) {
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
    Utilities: {base64Decode: s => Buffer.from(s, 'base64'), base64Encode: b => Buffer.from(b).toString('base64'), newBlob: (bytes, mime, name) => ({name, bytes: Buffer.from(bytes)})},
    ContentService: {createTextOutput: t => ({text: t, setMimeType() { return this; }}), MimeType: {JSON: 'json'}},
  };
  const src = fs.readFileSync(path, 'utf8').replace("'CHANGE-ME-to-a-long-private-phrase'", JSON.stringify(key));
  const api = new Function(...Object.keys(g), src + '\nreturn {doPost, doGet};')(...Object.values(g));
  return {post: body => JSON.parse(api.doPost({postData: {contents: body}}).text), sheets, folders};
};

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
  console.log('google_sheets_sync.gs self-test: PASS');
}
