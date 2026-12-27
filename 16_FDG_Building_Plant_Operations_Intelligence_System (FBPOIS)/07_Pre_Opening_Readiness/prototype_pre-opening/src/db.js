// Tiny reactive store. Records and photos live in IndexedDB (src/store.js);
// each record and each photo is its own row, so saving one item no longer
// rewrites everything. A failed write (quota, disabled storage) does not
// lose what the user typed: the in-memory state keeps the change, every
// listener still fires, and markSaveFailed raises a signal the UI picks up
// to show "Not saved. Free some space, then try again."
//
// Nothing deleted. Every move saves a history entry.

window.DB = (function () {
  var KEY = 'fbpois.preopen.slice1.v2';   // the old localStorage blob (read-only now)
  var SOURCE_VERSION = 2;                 // meta.sourceVersion after the stage-1 copy

  var state = {
    records: [],
    person: null,
    account: null,
    signedIn: false,
    step: 'floors-2',
    safety: null,
    anchor: null,
    accounts: {},
    setup: {},
    log: []
  };
  var listeners = new Set();
  var saveListeners = new Set();
  var saveFailed = null;   // null or { at, err }
  var _nowOverride = null; // tests only

  var SAMPLE_PEOPLE = window.PEOPLE;
  var SAMPLE_NAME = window.PROPERTY.name;
  var SAMPLE_FLOORS = window.PROPERTY.steps[0].floors;
  window.PROPERTY.steps.forEach(function (s) {
    var sampleDays = s.daysFromToday;
    Object.defineProperty(s, 'daysFromToday', { get: function () {
      var day = (state.setup.days || {})[s.id];
      return day ? daysUntilDay(day) : sampleDays;
    } });
  });

  // ---- time helpers ------------------------------------------------------
  // Asia/Manila is UTC+8 year-round. Lateness uses the phone's local day
  // shifted into that zone, so a day typed as 5 January 2027 is late once
  // Manila's clock passes midnight that day, whatever time zone the phone
  // was bought in. Tests move the clock with DB._setNow("YYYY-MM-DD").
  function now() { return _nowOverride ? new Date(_nowOverride) : new Date(); }
  function todayDay() {
    var d = now();
    // Shift into UTC+8 by adjusting the Unix time, then take the UTC day.
    var local = new Date(d.getTime() + (480 + d.getTimezoneOffset()) * 60000);
    return local.toISOString().slice(0, 10);
  }
  function parseDay(s) { var p = String(s).split('-').map(Number); return Date.UTC(p[0], p[1] - 1, p[2]); }
  function daysUntilDay(dueOn) {
    if (!dueOn) return 0;
    var t = parseDay(todayDay());
    var d = parseDay(dueOn);
    return Math.round((d - t) / 864e5);
  }
  function addDays(day, delta) {
    var t = new Date(parseDay(day) + delta * 864e5);
    return t.toISOString().slice(0, 10);
  }
  // The number used by every "due in / late by" check. A record created on
  // the phone stores dueOn (absolute, Asia/Manila), so lateness advances
  // with the real clock. A sample record keeps `due` as a delta, so the
  // sample "never goes stale" (02 section 6) wherever the clock is.
  function daysFromToday(delta, record) {
    if (record && record.dueOn) return daysUntilDay(record.dueOn);
    return (typeof delta === 'number') ? delta : 0;
  }
  function today() {
    var anchor = state.anchor || todayDay();
    return new Date(anchor + 'T00:00:00');
  }
  function dateFromDelta(d) { var t = today(); return new Date(t.getFullYear(), t.getMonth(), t.getDate() + d); }

  // ---- migration + load --------------------------------------------------
  // On first start, copy the old localStorage blob into IndexedDB row by
  // row. Legacy inline photos (data: URLs) are extracted into the photos
  // store, and the record keeps only the new photo id. The old blob stays
  // in place; running this twice does not double anything, because the
  // meta row sourceVersion is set once and gates the copy.
  function migrateFromLocalStorage() {
    return window.STORE.get('meta', 'sourceVersion').then(function (row) {
      var already = row && row.value >= SOURCE_VERSION;
      var raw;
      try { raw = localStorage.getItem(KEY); } catch (e) { raw = null; }
      if (!raw) {
        if (!already) return window.STORE.put('meta', { key: 'sourceVersion', value: SOURCE_VERSION });
        return null;
      }
      if (already) return null;   // already copied
      var parsed; try { parsed = JSON.parse(raw); } catch (e) { parsed = {}; }
      var records = (parsed.records || []).map(cleanIn);
      var photoJobs = [];
      records.forEach(function (r) {
        ['photo', 'photoAfter', 'copy'].forEach(function (f) {
          var v = r[f];
          if (typeof v === 'string' && v.indexOf('data:') === 0) {
            var id = window.PHOTOS.nextId();
            photoJobs.push(window.PHOTOS.putDataUrl(id, v));
            r[f] = id;
          } else if (v === 'stub.png') {
            r[f] = null;                    // the build-5 placeholder was never a real photo
          }
        });
      });
      return Promise.all(photoJobs).then(function () {
        return Promise.all([
          window.STORE.putAll('records', records),
          window.STORE.put('meta', { key: 'settings', value: metaFrom(parsed) }),
          window.STORE.put('meta', { key: 'sourceVersion', value: SOURCE_VERSION }),
          window.STORE.put('meta', { key: 'migratedAt', value: new Date().toISOString() }),
          window.STORE.put('meta', { key: 'migratedCount', value: records.length })
        ]);
      });
    }).catch(function (e) { console.warn('migration failed', e); throw e; });
  }
  // Legacy records sometimes stored the fallback "stub.png" when the
  // camera was cancelled. Treat that as no photo everywhere.
  function cleanIn(r) {
    if (r.photo === 'stub.png') r.photo = null;
    if (r.photoAfter === 'stub.png') r.photoAfter = null;
    if (r.history) r.history.forEach(function (h) {
      if (h.photo === 'stub.png') h.photo = null;
      if (h.photoAfter === 'stub.png') h.photoAfter = null;
    });
    return r;
  }
  function metaFrom(parsed) {
    return {
      person: parsed.person || null,
      account: parsed.account || parsed.person || null,
      signedIn: !!parsed.signedIn,
      step: parsed.step || 'floors-2',
      safety: parsed.safety || null,
      anchor: parsed.anchor || null,
      accounts: parsed.accounts || {},
      setup: parsed.setup || {},
      log: parsed.log || []
    };
  }

  function load() {
    return migrateFromLocalStorage()
      .then(function () {
        return Promise.all([
          window.STORE.getAll('records'),
          window.STORE.get('meta', 'settings')
        ]);
      })
      .then(function (results) {
        var records = results[0], settings = results[1] && results[1].value;
        state.records = records || [];
        if (settings) {
          state.person = settings.person;
          state.account = settings.account;
          state.signedIn = !!settings.signedIn;
          state.step = settings.step || 'floors-2';
          state.safety = settings.safety || null;
          state.anchor = settings.anchor || null;
          state.accounts = settings.accounts || {};
          state.setup = settings.setup || {};
          state.log = settings.log || [];
        }
        apply();
        if (!state.records || state.records.length === 0) return reseed();
        return null;
      })
      .catch(function (e) {
        console.warn('db load failed', e);
        // Still boot: show an empty hotel with the seed, do not crash.
        state.records = JSON.parse(JSON.stringify(window.SEED || []));
        state.anchor = todayDay();
        apply();
      });
  }

  // ---- in-memory writes + async flush ------------------------------------
  function emit(ev) { listeners.forEach(function (fn) { try { fn(ev); } catch (e) { console.error(e); } }); }
  function onChange(fn) { listeners.add(fn); return function () { listeners.delete(fn); }; }
  function onSave(fn) { saveListeners.add(fn); return function () { saveListeners.delete(fn); }; }
  function emitSave(ok, err) {
    saveListeners.forEach(function (fn) { try { fn({ ok: ok, err: err || null }); } catch (e) { console.error(e); } });
  }
  function markSaveFailed(err) {
    saveFailed = { at: new Date().toISOString(), err: err };
    emitSave(false, err);
  }
  function clearSaveFailed() {
    if (!saveFailed) return;
    saveFailed = null;
    emitSave(true);
  }
  function getSaveFailed() { return saveFailed; }

  // Save the settings bundle (person, step, setup…). Returns a Promise.
  function saveMeta() {
    return window.STORE.put('meta', { key: 'settings', value: {
      person: state.person,
      account: state.account,
      signedIn: state.signedIn,
      step: state.step,
      safety: state.safety,
      anchor: state.anchor,
      accounts: state.accounts,
      setup: state.setup,
      log: state.log
    } }).then(clearSaveFailed, function (err) { markSaveFailed(err); throw err; });
  }
  function putRecord(r) {
    return window.STORE.put('records', r).then(clearSaveFailed, function (err) { markSaveFailed(err); throw err; });
  }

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
    state.records = JSON.parse(JSON.stringify(window.SEED));
    state.anchor = todayDay();
    state.safety = null;
    // Replace the whole records store in one batch.
    return window.STORE.clear('records').then(function () {
      return window.STORE.putAll('records', state.records);
    }).then(function () { return saveMeta(); })
      .then(clearSaveFailed, function (err) { markSaveFailed(err); });
  }

  // ---- public store API --------------------------------------------------
  function all() { return state.records.slice(); }
  function byId(id) { return state.records.find(function (r) { return r.id === id; }); }
  function of(type) { return state.records.filter(function (r) { return r.type === type; }); }

  function personById(id) { return window.PEOPLE.find(function (p) { return p.id === id; }) || null; }
  function person() { return personById(state.person); }
  function account() { return personById(state.account); }
  function setPerson(id) {
    var p = personById(id);
    if (!p || p.closed || (p.position === 'app-owner' && state.account !== id)) return;
    state.person = id; saveMeta(); emit();
  }
  function viewer() {
    var a = account();
    return a && a.position === 'app-owner' && a.id !== state.person ? a : null;
  }
  function signIn(id) {
    var p = personById(id);
    if (!p || p.closed) return;
    state.person = id;
    state.account = id;
    state.signedIn = true;
    saveMeta(); emit();
  }
  function signOut() {
    state.person = null;
    state.account = null;
    state.signedIn = false;
    saveMeta(); emit();
  }
  function isSignedIn() {
    return state.signedIn && [account(), person()].every(function (p) { return p && !p.closed; });
  }

  function note(text, about) { state.log.push({ at: new Date().toISOString(), by: state.person, about: about || null, text: text }); }
  function log() { return state.log.slice(); }
  function setAccount(id, change, text) {
    if (!id) { var n = 1; while (personById('u-new-' + n)) n++; id = 'u-new-' + n; }
    state.accounts[id] = Object.assign({}, state.accounts[id], change);
    note(text, id);
    apply();
    saveMeta(); emit();
    return true;
  }
  function setSetup(change, lines) {
    state.setup = Object.assign({}, state.setup, change);
    lines.forEach(function (t) { note(t); });
    apply();
    saveMeta(); emit();
    return true;
  }
  function restore(everything) {
    if (everything) { state.accounts = {}; state.setup = {}; state.step = 'floors-2'; apply(); }
    note(everything ? 'Everything restored to the sample' : 'Sample records restored');
    return reseed().then(function () { emit(); });
  }

  function setStep(id) { state.step = id; saveMeta(); emit(); }
  function step() { return window.PROPERTY.steps.find(function (s) { return s.id === state.step; }) || window.PROPERTY.steps[0]; }
  function setSafety(text) { state.safety = text || null; saveMeta(); emit(); }
  function safety() { return state.safety; }

  // create and move return the record synchronously (with id). The save
  // happens in the background. A caller that wants to know the save
  // outcome awaits record.__save: a Promise that resolves to { ok, err }.
  // A failed save leaves the in-memory change in place — the user does
  // not lose what they typed — and markSaveFailed raises the save banner.
  function move(id, patch, history) {
    var r = byId(id);
    if (!r) return null;
    Object.assign(r, patch);
    r.history = r.history || [];
    r.history.push(signed(Object.assign({ at: new Date().toISOString() }, history)));
    emit();
    attachSave(r);
    return r;
  }
  function signed(line) { if (viewer()) line.via = state.account; return line; }

  function nextId(prefix) {
    var n = 1;
    while (byId(prefix + '-' + n)) n++;
    return prefix + '-' + n;
  }

  function create(record) {
    record.id = record.id || nextId(record.type || 'rec');
    record.sample = true;
    // A user-typed `due` in days becomes an absolute dueOn, so the record
    // ages against the phone's real clock from the moment it was created.
    if (typeof record.due === 'number' && !record.dueOn) record.dueOn = addDays(todayDay(), record.due);
    record.history = record.history || [{ at: new Date().toISOString(), move: 'Report', by: record.reporter || state.person, state: record.state }];
    record.history.forEach(signed);
    state.records.push(record);
    emit();
    attachSave(record);
    return record;
  }
  function attachSave(r) {
    var p = putRecord(r).then(
      function () { return { ok: true, record: r }; },
      function (err) { return { ok: false, err: err, record: r }; }
    );
    try { Object.defineProperty(r, '__save', { value: p, writable: true, enumerable: false, configurable: true }); } catch (e) {}
  }

  function lastDay(s) {
    var d = now();
    return new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate() + s.daysFromToday)).toISOString().slice(0, 10);
  }

  // ---- tests only --------------------------------------------------------
  function _setNow(iso) { _nowOverride = iso; }

  // Public: a promise that resolves once IndexedDB is ready. app.js waits
  // on this before the first render.
  var ready = load();

  return {
    ready: ready,
    all: all, byId: byId, of: of, move: move, create: create,
    person: person, setPerson: setPerson, personById: personById,
    account: account, viewer: viewer,
    signIn: signIn, signOut: signOut, isSignedIn: isSignedIn,
    log: log, setAccount: setAccount, setSetup: setSetup, restore: restore, lastDay: lastDay,
    step: step, setStep: setStep,
    safety: safety, setSafety: setSafety,
    onChange: onChange, onSave: onSave,
    markSaveFailed: markSaveFailed, clearSaveFailed: clearSaveFailed, getSaveFailed: getSaveFailed,
    reseed: reseed,
    today: today, todayDay: todayDay, dateFromDelta: dateFromDelta, daysFromToday: daysFromToday,
    daysUntilDay: daysUntilDay, addDays: addDays, now: now, _setNow: _setNow
  };
})();
