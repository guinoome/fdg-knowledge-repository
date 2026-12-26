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

  // Hotel Owner (added 2026-12-26). The pack names no owner position, so this is
  // a sample assumption: look at everything that decides the opening, change
  // nothing. Reporting a problem stays open, as it is for everyone.
  // No decisions: 02 section 1 keeps those between the sender and the Chief.
  const OWNER_FOLDERS = ['problems', 'permits', 'purchasing', 'summary'];
  const OWNER_TYPES = ['room', 'area', 'permit', 'purchase'];
  function readOnly(person) { return !!person && person.position === 'hotel-owner'; }
  function opens(person, folderId) {
    return !readOnly(person) || OWNER_FOLDERS.indexOf(folderId) >= 0;
  }

  function sees(person, record) {
    if (!person || !record) return false;
    // 1. safety notice: every person sees it (not a record here, handled in app).
    // 2. reported/asked: you see its state.
    if (record.reporter === person.id || record.by === person.id) return true;
    // Owner: the types above, plus anything that blocks or is late.
    if (readOnly(person)) {
      return OWNER_TYPES.indexOf(record.type) >= 0 ||
        window.GATES_LOGIC.allBlockers().concat(window.GATES_LOGIC.allLate())
          .some(function (b) { return b.item.id === record.id; });
    }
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
      var rd = deptOf(record);
      return rd === myDept || (myDept === 'operations' && rd === 'operations') || (myDept === 'maintenance' && rd === 'maintenance');
    }
    // 8. admin assistant: permits, purchases, memos, all files and posts
    if (person.position === 'admin-assistant') {
      return ['permit', 'purchase', 'file', 'post'].indexOf(record.type) >= 0;
    }
    return false;
  }

  // can(person, record, button) — reads the moves table in src/moves.js.
  // The only place that decides whether a button can fire (02 section 3).
  function can(person, record, button) {
    if (!person || !record) return false;
    if (readOnly(person) && button !== 'Report') return false;
    var p = person.position;
    var hist = record.history || [];
    var entries = (window.MOVES_BY_TYPE[record.type] || []).filter(function (m) { return m.button === button; });
    for (var i = 0; i < entries.length; i++) {
      var m = entries[i];
      if (m.from !== null && m.from.indexOf(record.state) < 0) continue;
      // who
      var okWho = m.who.some(function (w) {
        if (w === '*') return true;
        if (w === 'assigned') return record.person === person.id || record.reporter === person.id && button === 'Report';
        return w === p;
      });
      if (!okWho) continue;
      // notBy — the actor of any named prior move is shut out
      if (m.notBy) {
        var badActor = m.notBy.some(function (mv) {
          var h = hist.slice().reverse().find(function (x) { return x.move === mv; });
          return h && h.by === person.id;
        });
        if (badActor) continue;
      }
      return true;
    }
    return false;
  }

  // Can wait moves an item to a later step. Only a position that already has a
  // move on this kind of record may do it (02 section 5).
  function canDefer(person, record) {
    if (!person || !record || readOnly(person)) return false;
    return window.CAN_WAIT_TYPES.indexOf(record.type) >= 0 &&
      (window.MOVES_BY_TYPE[record.type] || []).some(function (m) { return m.who.indexOf(person.position) >= 0; });
  }

  // Which positions can make the next move, read from the moves table.
  function waitingOn(record) {
    var out = [];
    (window.MOVES_BY_TYPE[record.type] || []).forEach(function (m) {
      if (!m.from || m.from.indexOf(record.state) < 0) return;
      m.who.forEach(function (w) {
        if (w === 'assigned' || w === '*' || out.indexOf(w) >= 0) return;
        if (w === 'maintenance-supervisor' && deptOf(record) === 'operations') return;
        if (w === 'plant-supervisor' && deptOf(record) === 'maintenance') return;
        out.push(w);
      });
    });
    return out;
  }

  return { sees: sees, can: can, deptOf: deptOf, readOnly: readOnly, opens: opens, canDefer: canDefer, waitingOn: waitingOn };
})();
