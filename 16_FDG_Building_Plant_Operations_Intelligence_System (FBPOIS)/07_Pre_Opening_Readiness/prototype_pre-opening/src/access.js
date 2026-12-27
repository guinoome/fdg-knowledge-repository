// sees() and can(). Only place that decides access. Unclear → no.
// Checks run in order; first fit decides (02 section 4).

window.ACCESS = (function () {
  function deptOf(record) {
    if (record.type === 'snag' || record.type === 'test') {
      var sys = window.SYSTEMS[record.system];
      return sys ? sys.dept : null;
    }
    if (record.type === 'room' || record.type === 'area') return 'maintenance';
    if (record.type === 'permit' || record.type === 'purchase' || record.type === 'file' || record.type === 'post') return 'admin';
    if (record.type === 'decision') return 'decision';
    return null;
  }

  function areaOf(record) {
    // Floor-based: 2-floor area is 3..6. Only used by area-manager.
    if (record.type === 'room') return { floor: record.floor };
    if (record.type === 'snag' && /^room-(\d+)/.test(record.place)) {
      return { floor: Math.floor(parseInt(RegExp.$1, 10) / 100) };
    }
    return null;
  }

  // App Owner: the founder. On 2026-12-27 he said he owns the hotel, is the only
  // user for now and must see everything. So this account sees every record and
  // can make every move. The rules for the other positions are unchanged.
  const OWNER_FOLDERS = ['hotel', 'accounts', 'comments', 'changes', 'app'];
  function runsApp(person) { return !!person && person.position === 'app-owner'; }
  function opens(person, folderId) {
    return !!person && (runsApp(person) || OWNER_FOLDERS.indexOf(folderId) < 0);
  }
  // Nobody changes their own account, and there is one App Owner.
  function manages(person, target) {
    return runsApp(person) && !!target && target.id !== person.id && !runsApp(target);
  }

  function sees(person, record) {
    if (!person || !record) return false;
    if (runsApp(person)) return true;
    // 1. safety notice: every person sees it (not a record here, handled in app).
    // 2. reported/asked: you see its state.
    if (record.reporter === person.id || record.by === person.id) return true;
    // 3. technician: only records assigned to you.
    if (person.position === 'technician') return record.person === person.id;
    // 4. chief: everything. Screens show only blockers/late/decisions.
    if (person.position === 'chief-engineer') return true;
    // 5. area manager: floors/systems you own, and all Admin.
    if (person.position === 'area-manager') {
      if (['permit', 'purchase', 'file', 'post'].indexOf(record.type) >= 0) return true;
      var area = window.PROPERTY.areas[0]; // sample: Ben
      var a = areaOf(record);
      if (a && area.floors.indexOf(a.floor) >= 0) return true;
      if (record.type === 'decision') return record.by === person.id; // only ones you sent
      return false;
    }
    // 6. duty engineer / service manager: everything except decisions someone else sent
    if (person.position === 'duty-engineer' || person.position === 'service-manager') {
      if (record.type === 'decision') return record.by === person.id;
      return true;
    }
    // 7. supervisor: own department's snags/tests/rooms/files/posts
    if (person.position === 'maintenance-supervisor' || person.position === 'plant-supervisor') {
      var myDept = person.dept;
      if (['snag', 'test', 'room', 'area', 'file', 'post'].indexOf(record.type) < 0) return false;
      if (record.type === 'room' || record.type === 'area') return myDept === 'maintenance';
      // A file names its department and a post its team; Admin only keeps them.
      return (record.type === 'file' ? record.dept : record.type === 'post' ? record.team : deptOf(record)) === myDept;
    }
    // 8. admin assistant: permits, purchases, memos, all files and posts
    if (person.position === 'admin-assistant') {
      return ['permit', 'purchase', 'file', 'post'].indexOf(record.type) >= 0;
    }
    return false;
  }

  // can(person, record, button) — reads the moves table in src/moves.js.
  // The only place that decides whether a button can fire (02 section 3).
  function can(person, record, button) { return !!moveFor(person, record, button); }
  // The row of the moves table this person may use, or null.
  function moveFor(person, record, button) {
    if (!person || !record) return null;
    var owner = runsApp(person);
    var p = person.position;
    var entries = (window.MOVES_BY_TYPE[record.type] || []).filter(function (m) { return m.button === button; });
    for (var i = 0; i < entries.length; i++) {
      var m = entries[i];
      if (m.from !== null && m.from.indexOf(record.state) < 0) continue;
      // One person fixes and verifies a snag in two moves of his own; the five
      // moves meant for a team stay with the team.
      if (owner && record.type === 'snag' && m.who.indexOf('app-owner') < 0 && m.who.indexOf('*') < 0) continue;
      // who
      var okWho = owner || m.who.some(function (w) {
        if (w === '*') return true;
        if (w === 'assigned') return record.person === person.id || record.reporter === person.id && button === 'Report';
        return w === p;
      });
      if (!okWho) continue;
      // notBy — the actor of any named prior move is shut out
      if (!owner && sameHand(person, record, m)) continue;
      return m;
    }
    return null;
  }
  // True when this move needs a second person and this is the first one again.
  function sameHand(person, record, m) {
    return (m.notBy || []).some(function (mv) {
      var h = (record.history || []).slice().reverse().find(function (x) { return x.move === mv; });
      return h && h.by === person.id;
    });
  }
  // A room, a public area, or a machine that is not a record of its own.
  function seesPlace(person, place) {
    if (!person || !place) return false;
    if (runsApp(person) || ['chief-engineer', 'duty-engineer', 'service-manager'].indexOf(person.position) >= 0) return true;
    if (place.record && (place.record.type === 'room' || place.record.type === 'area')) return sees(person, place.record);
    var sys = window.SYSTEMS[place.system];
    return !!person.dept && person.position !== 'technician' && (sys ? sys.dept : 'operations') === person.dept;
  }

  // Can wait moves an item to a later step. Only a position that already has a
  // move on this kind of record may do it (02 section 5).
  function canDefer(person, record) {
    if (!person || !record) return false;
    return window.CAN_WAIT_TYPES.indexOf(record.type) >= 0 &&
      (runsApp(person) || (window.MOVES_BY_TYPE[record.type] || []).some(function (m) { return m.who.indexOf(person.position) >= 0; }));
  }

  return { sees: sees, can: can, moveFor: moveFor, sameHand: sameHand, seesPlace: seesPlace, deptOf: deptOf, runsApp: runsApp, manages: manages, opens: opens, canDefer: canDefer };
})();
