// Tiny reactive store backed by localStorage. Holds records (array) + settings.
// Nothing deleted. Every move saves a history entry.

window.DB = (function () {
  // v2 bumped on 2026-12-24 for the new building model (floors 5-19, 25
  // rooms on 5-18, 7 on 19, roof-deck plant items). Existing v1 data is
  // ignored on load so the new seed takes effect.
  const KEY = 'fbpois.preopen.slice1.v2';
  const state = {
    records: [],
    person: null,     // active sample person id
    signedIn: false,  // true once the login screen has been used (slice 3 gate)
    step: 'floors-2', // which opening step the Chief/Area views are on
    safety: null,     // active safety notice text (slice 5 real; slice 1 stub)
    anchor: null      // ISO date string of the sample's clock anchor (23 Dec 2026)
  };
  const listeners = new Set();

  function load() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        state.records = parsed.records || [];
        state.person = parsed.person || null;
        state.signedIn = !!parsed.signedIn;
        state.step = parsed.step || 'floors-2';
        state.safety = parsed.safety || null;
        state.anchor = parsed.anchor || null;
      }
    } catch (e) { console.warn('db load failed', e); }
    if (!state.records || state.records.length === 0) reseed();
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); }
    catch (e) { console.warn('db save failed', e); }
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

  function setPerson(id) { state.person = id; save(); emit(); }
  function person() {
    return window.PEOPLE.find(function (p) { return p.id === state.person; }) || null;
  }

  // Slice 3 — sample sign-in. No real auth, no token: a role-picker that
  // the app remembers. FSIS-0805 real-release gate still applies to any
  // production deployment (JWT, session revocation, deletion, lockouts).
  function signIn(id) {
    state.person = id;
    state.signedIn = true;
    save(); emit();
  }
  function signOut() {
    state.person = null;
    state.signedIn = false;
    save(); emit();
  }
  function isSignedIn() { return !!state.signedIn && !!state.person; }
  function setStep(id) { state.step = id; save(); emit(); }
  function step() { return window.PROPERTY.steps.find(function (s) { return s.id === state.step; }) || window.PROPERTY.steps[0]; }
  function setSafety(text) { state.safety = text || null; save(); emit(); }
  function safety() { return state.safety; }

  // Move a record from one state to another, saving who/when/from/to/reason.
  function move(id, patch, history) {
    const r = byId(id);
    if (!r) return false;
    Object.assign(r, patch);
    r.history = r.history || [];
    r.history.push(Object.assign({ at: new Date().toISOString() }, history));
    save(); emit();
    return true;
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

  load();
  return {
    all: all, byId: byId, of: of, move: move, create: create,
    person: person, setPerson: setPerson,
    signIn: signIn, signOut: signOut, isSignedIn: isSignedIn,
    step: step, setStep: setStep,
    safety: safety, setSafety: setSafety,
    onChange: onChange, reseed: reseed,
    today: today, dateFromDelta: dateFromDelta, daysFromToday: daysFromToday
  };
})();
