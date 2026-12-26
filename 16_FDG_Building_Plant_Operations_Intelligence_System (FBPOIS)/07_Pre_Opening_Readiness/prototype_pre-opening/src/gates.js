// Opening-step gate computation (02 section 5).
// Returns for each gate: state (No data | Blocker | Done | Late | On time), x of y.
// "Dash" when every item of a gate can wait (slice 2 shows the dash on the UI;
// slice 1 passes the 2-floor counts on the sample).

window.GATES_LOGIC = (function () {
  const DONE_SNAG = ['Closed'];
  const DONE_TEST = ['Accepted'];
  const DONE_ROOM = ['Released'];
  const DONE_PERMIT = ['Checked', 'Not needed'];
  const DONE_FILE = ['Filed'];
  const DONE_POST = ['Trained'];

  function isLate(rec) {
    // The step's active-items filter already decides whether a canWait item
    // counts; isLate just answers "is this past its due date".
    var daysLeft = window.DB.daysFromToday(rec.due || 0);
    return daysLeft < 0;
  }
  function isFailedOrRefused(rec) {
    if (rec.type === 'test') return rec.state === 'Failed';
    if (rec.type === 'permit') return rec.state === 'Refused';
    return false;
  }
  function roomsForStep(step) {
    var floors = step.floors === 'all' ? window.PROPERTY.floors : step.floors;
    return window.DB.of('room').filter(function (r) { return floors.indexOf(r.floor) >= 0; });
  }

  function gateItems(gateId, step) {
    var all = window.DB.all();
    var floors = step.floors === 'all' ? window.PROPERTY.floors : step.floors;
    if (gateId === 'rooms') return roomsForStep(step);
    if (gateId === 'areas') return window.DB.of('area');
    if (gateId === 'permits') return window.DB.of('permit');
    if (gateId === 'team')    return window.DB.of('post');
    if (gateId === 'handover')return window.DB.of('file');
    // Fire/Power/Water/Cooling/Lifts = tests on that gate + critical snags on
    // that gate's MACHINES (not rooms or areas — per 02 section 5: "critical
    // snags on its machines"; room snags count via the Rooms gate instead).
    var tests = window.DB.of('test').filter(function (t) { return t.gate === gateId; });
    var machineIds = window.PROPERTY.machines
      .filter(function (m) { return (window.SYSTEMS[m.system] || {}).gate === gateId; })
      .map(function (m) { return m.id; });
    var critSnags = window.DB.of('snag').filter(function (s) {
      return machineIds.indexOf(s.place) >= 0 && s.critical && s.state !== 'Closed';
    });
    // For Cooling: per-floor tests follow their floor's step
    tests = tests.filter(function (t) { if (!t.floor) return true; return floors.indexOf(t.floor) >= 0; });
    return tests.concat(critSnags);
  }

  function done(item) {
    if (item.type === 'snag')   return DONE_SNAG.indexOf(item.state) >= 0;
    if (item.type === 'test')   return DONE_TEST.indexOf(item.state) >= 0;
    if (item.type === 'room')   return DONE_ROOM.indexOf(item.state) >= 0;
    if (item.type === 'area')   return DONE_ROOM.indexOf(item.state) >= 0;
    if (item.type === 'permit') return DONE_PERMIT.indexOf(item.state) >= 0;
    if (item.type === 'file')   return DONE_FILE.indexOf(item.state) >= 0;
    if (item.type === 'post')   return DONE_POST.indexOf(item.state) >= 0;
    return false;
  }

  function gateState(gateId, step) {
    var items = gateItems(gateId, step);
    if (items.length === 0) return { state: 'No data', x: 0, y: 0 };
    // canWait pushes an item from floors-2 into soft-open. In the first step
    // canWait items don't count; in a later step they do (they rolled over).
    var isFirstStep = step.id === window.PROPERTY.steps[0].id;
    var activeItems = isFirstStep ? items.filter(function (it) { return !it.canWait; }) : items;
    if (activeItems.length === 0) return { state: 'Dash', x: items.filter(done).length, y: 0 };

    var y = activeItems.length;
    var doneItems = activeItems.filter(done);
    var openItems = activeItems.filter(function (it) { return !done(it); });

    var hasCriticalBlocker = openItems.some(function (it) {
      var critical = it.critical || (it.type === 'room' && hasOpenCriticalSnagInRoom(it)) || (it.type === 'area' && hasOpenCriticalSnagInArea(it));
      return critical && (isFailedOrRefused(it) || isLate(it));
    });
    if (hasCriticalBlocker) return { state: 'Blocker', x: doneItems.length, y: y };

    var hasLate = openItems.some(function (it) { return isFailedOrRefused(it) || isLate(it); });
    if (doneItems.length === y) return { state: 'Done', x: y, y: y };
    if (hasLate) return { state: 'Late', x: doneItems.length, y: y };
    return { state: 'On time', x: doneItems.length, y: y };
  }

  function hasOpenCriticalSnagInRoom(room) {
    return window.DB.of('snag').some(function (s) {
      return s.place === room.id && s.critical && s.state !== 'Closed';
    });
  }
  function hasOpenCriticalSnagInArea(area) {
    return window.DB.of('snag').some(function (s) {
      return s.place === area.id && s.critical && s.state !== 'Closed';
    });
  }

  // Blockers only: a critical item that is failed/refused or past its due date.
  // Deduped across both steps; a can-wait item on step A still blocks step B.
  function allBlockers() {
    var out = [];
    window.PROPERTY.steps.forEach(function (step) {
      window.GATES.forEach(function (g) {
        gateItems(g.id, step).filter(function (it) { return !done(it); }).forEach(function (it) {
          // A can-wait item on this step is not a blocker FOR this step,
          // but it may still block a later step; keep it so dedup catches it.
          if (it.canWait && step.id === 'floors-2') return;
          var critical = it.critical;
          // Rooms/areas are critical when they hold a critical open snag
          if (it.type === 'room')  critical = critical || hasOpenCriticalSnagInRoom(it);
          if (it.type === 'area')  critical = critical || hasOpenCriticalSnagInArea(it);
          if (!critical) return;
          if (!(isFailedOrRefused(it) || isLate(it))) return;
          out.push({ gate: g.id, step: step.id, item: it });
        });
      });
    });
    var seen = {};
    return out.filter(function (b) { if (seen[b.item.id]) return false; seen[b.item.id] = true; return true; });
  }

  // Late items (non-blocker): non-critical + late OR failed/refused, deduped.
  function allLate() {
    var out = [];
    window.PROPERTY.steps.forEach(function (step) {
      window.GATES.forEach(function (g) {
        gateItems(g.id, step).filter(function (it) { return !done(it); }).forEach(function (it) {
          if (it.canWait && step.id === 'floors-2') return;
          var critical = it.critical;
          if (it.type === 'room') critical = critical || hasOpenCriticalSnagInRoom(it);
          if (it.type === 'area') critical = critical || hasOpenCriticalSnagInArea(it);
          if (critical) return;
          if (!(isFailedOrRefused(it) || isLate(it))) return;
          out.push({ gate: g.id, step: step.id, item: it });
        });
      });
    });
    var seen = {};
    return out.filter(function (b) { if (seen[b.item.id]) return false; seen[b.item.id] = true; return true; });
  }

  return {
    gateState: gateState, gateItems: gateItems, done: done, isLate: isLate,
    allBlockers: allBlockers, allLate: allLate,
    hasOpenCriticalSnagInRoom: hasOpenCriticalSnagInRoom,
    hasOpenCriticalSnagInArea: hasOpenCriticalSnagInArea
  };
})();
