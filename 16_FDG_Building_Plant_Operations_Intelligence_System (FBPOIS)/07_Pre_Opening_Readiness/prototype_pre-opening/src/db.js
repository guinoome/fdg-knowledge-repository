// Tiny reactive store backed by localStorage. Holds records (array) + settings.
// Nothing deleted. Every move saves a history entry.

window.DB = (function () {
  // v2 bumped on 2026-12-24 for the new building model (floors 5-19, 25
  // rooms on 5-18, 7 on 19, roof-deck plant items). Existing v1 data is
  // ignored on load so the new seed takes effect.
  const KEY = 'fbpois.preopen.slice1.v2';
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
    log: []           // every account and settings change, oldest first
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

  function load() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        state.records = parsed.records || [];
        state.person = parsed.person || null;
        state.account = parsed.account || state.person;
        state.signedIn = !!parsed.signedIn;
        state.step = parsed.step || 'floors-2';
        state.safety = parsed.safety || null;
        state.anchor = parsed.anchor || null;
        state.accounts = parsed.accounts || {};
        state.setup = parsed.setup || {};
        state.log = parsed.log || [];
      }
    } catch (e) { console.warn('db load failed', e); }
    apply();
    if (!state.records || state.records.length === 0) reseed();
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); return true; }
    catch (e) { console.warn('db save failed', e); return false; }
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
    // Anchor the sample clock to today, so the deltas resolve as intended.
    state.anchor = new Date().toISOString().slice(0, 10);
    state.safety = null;
    save();
  }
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
    state.person = id; save(); emit();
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
    save(); emit();
  }
  function signOut() {
    state.person = null;
    state.account = null;
    state.signedIn = false;
    save(); emit();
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
    var ok = save(); emit();
    return ok;
  }
  function setSetup(change, lines) {
    state.setup = Object.assign({}, state.setup, change);
    lines.forEach(function (t) { note(t); });
    apply();
    var ok = save(); emit();
    return ok;
  }
  // Puts the sample back. The log stays, so it still shows what was undone.
  function restore(everything) {
    if (everything) { state.accounts = {}; state.setup = {}; state.step = 'floors-2'; apply(); }
    note(everything ? 'Everything restored to the sample' : 'Sample records restored');
    reseed(); emit();
  }

  function setStep(id) { state.step = id; save(); emit(); }
  function step() { return window.PROPERTY.steps.find(function (s) { return s.id === state.step; }) || window.PROPERTY.steps[0]; }
  function setSafety(text) { state.safety = text || null; save(); emit(); }
  function safety() { return state.safety; }

  // Move a record from one state to another, saving who/when/from/to/reason.
  // A move made while viewing as someone also names the App Owner who made it.
  function move(id, patch, history) {
    const r = byId(id);
    if (!r) return false;
    Object.assign(r, patch);
    r.history = r.history || [];
    r.history.push(signed(Object.assign({ at: new Date().toISOString() }, history)));
    save(); emit();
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
    record.sample = true;
    record.history = record.history || [{ at: new Date().toISOString(), move: 'Report', by: record.reporter || state.person, state: record.state }];
    record.history.forEach(signed);
    state.records.push(record);
    save(); emit();
    return record;
  }

  // Time helpers: deltas → real Date relative to install moment.
  function today() {
    // Use the day the user first opened the app as the clock anchor.
    const anchor = state.anchor || new Date().toISOString().slice(0, 10);
    return new Date(anchor + 'T00:00:00');
  }
  function dateFromDelta(d) {
    const t = today();
    return new Date(t.getFullYear(), t.getMonth(), t.getDate() + d);
  }
  function daysFromToday(delta) {
    // Sample "never goes stale" (02 section 6): a seed delta of 0 is always
    // "due today" from the user's perspective. New records get a delta relative
    // to today at the moment they were created, so they age correctly inside
    // one session; the seed and anything persisted is treated as fresh.
    return (typeof delta === 'number') ? delta : 0;
  }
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

  load();
  return {
    all: all, byId: byId, of: of, move: move, create: create,
    person: person, setPerson: setPerson, personById: personById,
    account: account, viewer: viewer,
    signIn: signIn, signOut: signOut, isSignedIn: isSignedIn,
    log: log, setAccount: setAccount, setSetup: setSetup, restore: restore, lastDay: lastDay,
    step: step, setStep: setStep,
    safety: safety, setSafety: setSafety,
    onChange: onChange, reseed: reseed,
    today: today, dateFromDelta: dateFromDelta, daysFromToday: daysFromToday
  };
})();
