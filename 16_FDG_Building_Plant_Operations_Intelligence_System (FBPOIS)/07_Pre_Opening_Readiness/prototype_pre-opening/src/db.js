// Records and photos, kept on this phone in IndexedDB. Each record and each
// photo is its own row, so saving one item never rewrites everything. Reads are
// instant from memory. A change shows at once, is written behind it, and is
// taken back if the phone could not store it. Every move saves a history entry.

window.DB = (function () {
  const NAME = 'fbpois-preopen';
  // Build 5 and older kept everything here. It is copied over once, then left.
  const OLD_KEY = 'fbpois.preopen.slice1.v2';
  const PHOTO_FIELDS = ['photo', 'photoAfter', 'copy'];
  const state = {
    records: [],
    person: null,     // the sample person whose screens are open
    account: null,    // who signed in; differs from person while the App Owner views as someone
    signedIn: false,  // true once the login screen has been used (slice 3 gate)
    step: 'floors-2', // which opening step the Chief/Area views are on
    safety: null,     // active safety notice text (slice 5 real; slice 1 stub)
    anchor: null,     // ISO date string of the sample's clock anchor (23 Dec 2026)
    accounts: {},     // account changes made on this phone, by person id
    setup: {},        // hotel name, first floors and last days typed on this phone
    log: [],          // every account and settings change, oldest first
    real: false       // true once the founder starts with his own hotel
  };
  const listeners = new Set();

  const SAMPLE_PEOPLE = window.PEOPLE;
  const SAMPLE_NAME = window.PROPERTY.name;
  const SAMPLE_FLOORS = window.PROPERTY.steps[0].floors;
  // A last day typed on this phone counts from the phone's real date. Without
  // one, the sample keeps its fixed number of days so it never goes stale.
  window.PROPERTY.steps.forEach(function (s) {
    var sampleDays = s.daysFromToday;
    Object.defineProperty(s, 'daysFromToday', { get: function () {
      var day = (state.setup.days || {})[s.id];
      return day ? daysUntil(day) : sampleDays;
    } });
  });

  // ---- storage ------------------------------------------------------------
  let idb = null;
  const saved = {};          // record id -> text of the last stored version
  let savedMeta = '';
  const newPhotos = {};      // photo id -> file, until its record is stored
  let pending = [];
  const failListeners = new Set();

  function open() {
    return new Promise(function (resolve, reject) {
      const q = indexedDB.open(NAME, 1);
      q.onupgradeneeded = function () {
        q.result.createObjectStore('records', { keyPath: 'id' });
        q.result.createObjectStore('photos');
        q.result.createObjectStore('meta');
      };
      q.onsuccess = function () { resolve(q.result); };
      q.onerror = function () { reject(q.error); };
      q.onblocked = function () { reject(new Error('blocked')); };
    });
  }
  function read(store, key) {
    return new Promise(function (resolve, reject) {
      const s = idb.transaction(store).objectStore(store);
      const q = key === undefined ? s.getAll() : s.get(key);
      q.onsuccess = function () { resolve(q.result); };
      q.onerror = function () { reject(q.error); };
    });
  }
  function metaText() { return JSON.stringify(Object.assign({}, state, { records: undefined })); }
  function nextSeq() { return state.records.reduce(function (m, r) { return Math.max(m, r.seq || 0); }, 0) + 1; }
  function photosOf(r) { return PHOTO_FIELDS.map(function (f) { return r[f]; }).filter(function (id) { return id && newPhotos[id]; }); }

  // Writes the named records, their new photos and the settings together: all
  // of it is stored, or none. replaceAll empties the store first.
  function commit(ids, replaceAll) {
    const texts = {}, photos = [], meta = metaText(), wasMeta = savedMeta;
    const before = replaceAll ? Object.assign({}, saved) : null;
    ids.forEach(function (id) {
      const r = byId(id);
      if (!r) return;
      if (!r.seq) r.seq = nextSeq();                             // the store returns rows by id; lists keep this order
      texts[id] = JSON.stringify(r);
      photosOf(r).forEach(function (p) { photos.push(p); });
    });
    const p = new Promise(function (resolve) {
      let tx;
      const failed = function (e) { console.warn('save failed', e); undo(); resolve(false); };
      try {
        // strict: "saved" means on the phone's storage, not only in its memory
        tx = idb.transaction(['records', 'photos', 'meta'], 'readwrite', { durability: 'strict' });
        tx.oncomplete = function () {
          if (replaceAll) Object.keys(saved).forEach(function (id) { delete saved[id]; });
          Object.assign(saved, texts);
          savedMeta = meta;
          photos.forEach(function (id) { delete newPhotos[id]; });
          resolve(true);
        };
        tx.onabort = function () { failed(tx.error); };
        if (replaceAll) tx.objectStore('records').clear();
        Object.keys(texts).forEach(function (id) { tx.objectStore('records').put(JSON.parse(texts[id])); });
        photos.forEach(function (id) { tx.objectStore('photos').put(newPhotos[id], id); });
        tx.objectStore('meta').put(meta, 'state');
      } catch (e) {
        if (tx) { try { tx.abort(); return; } catch (x) { /* already over */ } }
        failed(e);
      }
    });
    function undo() {
      if (replaceAll) state.records = Object.keys(before).map(function (id) { return JSON.parse(before[id]); });
      else Object.keys(texts).forEach(function (id) {
        const at = state.records.findIndex(function (r) { return r.id === id; });
        if (at < 0 || JSON.stringify(state.records[at]) !== texts[id]) return;  // changed again since
        if (saved[id]) state.records[at] = JSON.parse(saved[id]); else state.records.splice(at, 1);
      });
      photos.forEach(function (id) { delete newPhotos[id]; });
      if (metaText() === meta && wasMeta) { Object.assign(state, JSON.parse(wasMeta)); apply(); }
      refreshDates();
      emit();
      failListeners.forEach(function (fn) { fn(); });
    }
    pending.push(p);
    p.then(function () { pending = pending.filter(function (x) { return x !== p; }); });
    return p;
  }
  // True once everything changed so far is stored, false when any of it was not.
  function flush() { return Promise.all(pending).then(function (r) { return r.every(Boolean); }); }
  function onFail(fn) { failListeners.add(fn); }

  function addPhoto(file) {
    const id = 'ph-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
    newPhotos[id] = file;
    return id;
  }
  function photo(id) { return newPhotos[id] ? Promise.resolve(newPhotos[id]) : read('photos', id); }

  function ready() {
    return open().then(function (d) {
      idb = d;
      idb.onversionchange = function () { idb.close(); };
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
      return Promise.all([read('meta', 'state'), read('records')]);
    }).then(function (got) {
      if (got[0]) {
        Object.assign(state, JSON.parse(got[0]));
        state.records = got[1].sort(function (a, b) { return a.seq - b.seq; });
        state.records.forEach(function (r) { saved[r.id] = JSON.stringify(r); });
        savedMeta = got[0];
        apply(); refreshDates(); trimOldCopy();
        return true;
      }
      return bringOver();
    });
  }
  // First start after build 5: copy its records, settings and photos across.
  function bringOver() {
    let old = null;
    try { old = JSON.parse(localStorage.getItem(OLD_KEY)); } catch (e) { console.warn('old data unreadable', e); }
    if (!old || !old.records || !old.records.length) { apply(); reseed(); return flush().then(must); }
    Object.keys(state).forEach(function (k) { if (old[k] !== undefined && old[k] !== null) state[k] = old[k]; });
    state.account = state.account || state.person;
    state.records.forEach(function (r) {
      fixDate(r);
      PHOTO_FIELDS.forEach(function (f) {
        if (r[f] === 'stub.png') delete r[f];                    // build 5 stored this when no photo was taken
        else if (/^data:/.test(r[f] || '')) r[f] = addPhoto(toFile(r[f]));
      });
    });
    apply(); refreshDates();
    const n = state.records.length, photos = Object.keys(newPhotos).length;
    commit(state.records.map(function (r) { return r.id; }));
    return flush().then(must).then(function () { return Promise.all([read('records'), read('photos')]); }).then(function (got) {
      if (got[0].length !== n || got[1].length !== photos) throw new Error('copy incomplete');
      return true;
    });
  }
  function must(ok) { if (!ok) throw new Error('not saved'); return true; }
  // The old copy stays as a safety net. From the second start its photos go,
  // because they are stored twice and would leave no room for comments.
  function trimOldCopy() {
    try {
      const raw = localStorage.getItem(OLD_KEY);
      if (!raw || raw.indexOf('data:image') < 0) return;
      localStorage.setItem(OLD_KEY, raw.replace(/"data:image[^"]*"/g, 'null'));
    } catch (e) { console.warn('old copy left as it is', e); }
  }
  function toFile(dataUrl) {
    const comma = dataUrl.indexOf(','), raw = atob(dataUrl.slice(comma + 1)), bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return new Blob([bytes], { type: (/^data:([^;,]+)/.exec(dataUrl) || [])[1] || 'image/jpeg' });
  }

  // ---- dates --------------------------------------------------------------
  // What a person enters is a real day (dueOn, YYYY-MM-DD) and `due` is the
  // number of days left on the phone's calendar. Sample records have no dueOn,
  // so the sample stays fresh. On the real hotel, an item without its own day
  // is due on the last day of its opening step.
  function dayAfter(n, from) {
    const d = from ? new Date(from) : new Date();
    d.setHours(12, 0, 0, 0); d.setDate(d.getDate() + n);
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  }
  function setDay(r, from) {
    if (typeof r.due === 'number') r.dueOn = dayAfter(r.due, from);
    if (typeof r.expiry === 'number') r.expiresOn = dayAfter(r.expiry, from);
  }
  // Old records hold only "in 5 days", counted from the day it was typed.
  function fixDate(r) {
    const typed = (r.history || []).filter(function (h, i) { return h.at !== 'seed' && (i === 0 || typeof h.due === 'number' || typeof h.expiry === 'number'); }).pop();
    if (typed && !r.dueOn) setDay(r, typed.at);
  }
  function refreshDates() {
    const steps = window.PROPERTY.steps, last = steps[steps.length - 1];
    state.records.forEach(function (r) {
      if (r.dueOn) r.due = daysUntil(r.dueOn);
      else if (state.real && r.type !== 'snag') {
        r.due = (r.canWait || (r.floor && steps[0].floors.indexOf(r.floor) < 0) ? last : steps[0]).daysFromToday;
      }
    });
  }

  // Lay this phone's account and hotel changes over the sample.
  function apply() {
    var known = SAMPLE_PEOPLE.map(function (p) { return p.id; });
    window.PEOPLE = SAMPLE_PEOPLE.map(function (p) { return Object.assign({}, p, state.accounts[p.id]); })
      .concat(Object.keys(state.accounts).filter(function (id) { return known.indexOf(id) < 0; })
        .map(function (id) { return Object.assign({ id: id }, state.accounts[id]); }));
    var first = window.PROPERTY.steps[0];
    window.PROPERTY.name = state.setup.name || SAMPLE_NAME;
    first.floors = state.setup.floors || SAMPLE_FLOORS;
    first.label = first.floors.length + (first.floors.length === 1 ? ' floor' : ' floors');
  }
  function reseed() {
    // Clone SEED deeply so mutations don't poison the seed.
    state.records = JSON.parse(JSON.stringify(window.SEED));
    state.anchor = dayAfter(0);
    state.safety = null;
    return commit(state.records.map(function (r) { return r.id; }), true);
  }
  // The founder's own hotel: the building, its plant and the lists of tests and
  // permits stay. Every sample result, snag, post, purchase and file goes.
  function startReal() {
    const at = new Date().toISOString(), first = { room: 'Inspection Required', area: 'Inspection Required', test: 'Planned', permit: 'To confirm', 'plant-item': 'Installed' };
    const line = signed({ at: at, move: 'Add', by: state.person });
    state.records = JSON.parse(JSON.stringify(window.SEED)).filter(function (r) { return first[r.type]; }).map(function (r) {
      delete r.sample; delete r.canWait; delete r.person;
      if (r.type !== 'plant-item') delete r.due;
      r.state = first[r.type];
      r.history = [Object.assign({ state: r.state }, line)];
      return r;
    });
    state.real = true;
    state.safety = null;
    note('Started with the real hotel. Sample records removed');
    refreshDates();
    const ok = commit(state.records.map(function (r) { return r.id; }), true);
    emit();
    return ok;
  }
  function hasOwnDays() { return window.PROPERTY.steps.every(function (s) { return !!(state.setup.days || {})[s.id]; }); }
  function isReal() { return !!state.real; }
  function emit() { listeners.forEach(function (fn) { try { fn(); } catch (e) { console.error(e); } }); }
  function onChange(fn) { listeners.add(fn); return function () { listeners.delete(fn); }; }

  function all() { return state.records.slice(); }
  function byId(id) { return state.records.find(function (r) { return r.id === id; }); }
  function of(type) { return state.records.filter(function (r) { return r.type === type; }); }

  function personById(id) { return window.PEOPLE.find(function (p) { return p.id === id; }) || null; }
  function person() { return personById(state.person); }
  function account() { return personById(state.account); }
  // A closed account cannot be opened, and nobody walks into the App Owner's.
  function setPerson(id) {
    var p = personById(id);
    if (!p || p.closed || (p.position === 'app-owner' && state.account !== id)) return;
    state.person = id; commit([]); emit();
  }
  // The App Owner, while looking through someone else's screens.
  function viewer() {
    var a = account();
    return a && a.position === 'app-owner' && a.id !== state.person ? a : null;
  }

  // Slice 3 — sample sign-in. No real auth, no token: a role-picker that
  // the app remembers. FSIS-0805 real-release gate still applies to any
  // production deployment (JWT, session revocation, deletion, lockouts).
  function signIn(id) {
    var p = personById(id);
    if (!p || p.closed) return;
    state.person = id;
    state.account = id;
    state.signedIn = true;
    commit([]); emit();
  }
  function signOut() {
    state.person = null;
    state.account = null;
    state.signedIn = false;
    commit([]); emit();
  }
  function isSignedIn() {
    return state.signedIn && [account(), person()].every(function (p) { return p && !p.closed; });
  }

  // ---- what only the App Owner changes ------------------------------------
  // Each writes a line to the log. Access is decided in access.js, not here.
  function note(text, about) { state.log.push({ at: new Date().toISOString(), by: state.person, about: about || null, text: text }); }
  function log() { return state.log.slice(); }
  function setAccount(id, change, text) {
    if (!id) { var n = 1; while (personById('u-new-' + n)) n++; id = 'u-new-' + n; }
    state.accounts[id] = Object.assign({}, state.accounts[id], change);
    note(text, id);
    apply();
    refreshDates();
    var ok = commit([]); emit();
    return ok;
  }
  function setSetup(change, lines) {
    state.setup = Object.assign({}, state.setup, change);
    lines.forEach(function (t) { note(t); });
    apply();
    refreshDates();
    var ok = commit([]); emit();
    return ok;
  }
  // Puts the sample back. The log stays, so it still shows what was undone.
  function restore(everything) {
    if (everything) { state.accounts = {}; state.setup = {}; state.step = 'floors-2'; apply(); }
    note(everything ? 'Everything restored to the sample' : 'Sample records restored');
    var ok = reseed(); emit();
    return ok;
  }

  function setStep(id) { state.step = id; commit([]); emit(); }
  function step() { return window.PROPERTY.steps.find(function (s) { return s.id === state.step; }) || window.PROPERTY.steps[0]; }
  function setSafety(text) { state.safety = text || null; commit([]); emit(); }
  function safety() { return state.safety; }

  // Move a record from one state to another, saving who/when/from/to/reason.
  // A move made while viewing as someone also names the App Owner who made it.
  function move(id, patch, history) {
    const r = byId(id);
    if (!r) return false;
    Object.assign(r, patch);
    if (typeof patch.due === 'number' || typeof patch.expiry === 'number') setDay(r);
    r.history = r.history || [];
    r.history.push(signed(Object.assign({ at: new Date().toISOString() }, history)));
    refreshDates();
    commit([id]); emit();
    return true;
  }
  function signed(line) {
    if (viewer()) line.via = state.account;
    return line;
  }

  function nextId(prefix) {
    var n = 1;
    while (byId(prefix + '-' + n)) n++;
    return prefix + '-' + n;
  }

  function create(record) {
    record.id = record.id || nextId(record.type || 'rec');
    if (!state.real) record.sample = true;
    if (!record.dueOn) setDay(record);
    record.history = record.history || [{ at: new Date().toISOString(), move: 'Report', by: record.reporter || state.person, state: record.state }];
    record.history.forEach(signed);
    state.records.push(record);
    refreshDates();
    commit([record.id]); emit();
    return record;
  }

  // Days left, kept up to date by refreshDates(). Nothing entered is not late.
  function daysFromToday(delta) { return (typeof delta === 'number') ? delta : 0; }
  // Whole days from the phone's own date to a typed day, 'YYYY-MM-DD'.
  function daysUntil(day) {
    var d = day.split('-').map(Number);
    var now = new Date();
    return Math.round((Date.UTC(d[0], d[1] - 1, d[2]) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 864e5);
  }
  // A step's last day as 'YYYY-MM-DD', on the phone's own calendar.
  function lastDay(s) {
    var now = new Date();
    return new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate() + s.daysFromToday)).toISOString().slice(0, 10);
  }

  return {
    ready: ready, flush: flush, onFail: onFail, addPhoto: addPhoto, photo: photo,
    refreshDates: refreshDates, startReal: startReal, isReal: isReal, hasOwnDays: hasOwnDays,
    all: all, byId: byId, of: of, move: move, create: create,
    person: person, setPerson: setPerson, personById: personById,
    account: account, viewer: viewer,
    signIn: signIn, signOut: signOut, isSignedIn: isSignedIn,
    log: log, setAccount: setAccount, setSetup: setSetup, restore: restore, lastDay: lastDay,
    step: step, setStep: setStep,
    safety: safety, setSafety: setSafety,
    onChange: onChange, daysFromToday: daysFromToday
  };
})();
