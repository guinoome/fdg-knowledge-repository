// Seed records per 02 section 6. All dates as day-offsets from TODAY of the pack
// (23 Dec 2026 clock anchor). We store day deltas and resolve to a real Date at
// render time so the sample doesn't go stale.
//
// Snags, tests, rooms, areas, permits, posts, purchases, decisions, files.

window.SEED = (function () {
  const D = (n) => n; // day delta (today = 0; 20 means due in 20 days; -3 means 3 days late)

  // ---- Snags (critical in bold rooms) --------------------------------------
  // All dues are 23 Dec by default; re-map 23 Dec → 0, 28 Dec → +5, 26 Dec → +3, etc.
  const snags = [
    { id: 's1',  place: 'room-812',  system: 'sys-ac',       problem: 'Leaking',      critical: true,  state: 'Assigned',  person: 'u-rey',  due: D(0),  reporter: 'u-joel' },
    { id: 's2',  place: 'room-906',  system: 'sys-ac',       problem: 'Leaking',      critical: false, state: 'New',       person: null,     due: D(0),  reporter: 'u-rey' },
    { id: 's3',  place: 'room-712',  system: 'sys-light',    problem: 'Not working',  critical: false, state: 'New',       person: null,     due: D(0),  reporter: 'u-joel' },
    { id: 's4',  place: 'room-806',  system: 'sys-light',    problem: 'Damaged',      critical: false, state: 'New',       person: null,     due: D(0),  reporter: 'u-joel' },
    { id: 's5',  place: 'room-1003', system: 'sys-finish',   problem: 'Not finished', critical: false, state: 'New',       person: null,     due: D(0),  reporter: 'u-rey' },
    { id: 's6',  place: 'room-701',  system: 'sys-door',     problem: 'Not closing',  critical: false, state: 'Completed', person: 'u-joel', due: D(5),  reporter: 'u-joel' },
    { id: 's7',  place: 'room-607',  system: 'sys-plumbing', problem: 'Leaking',      critical: false, state: 'Completed', person: 'u-joel', due: D(5),  reporter: 'u-joel' },
    { id: 's8',  place: 'room-506',  system: 'sys-finish',   problem: 'Not finished', critical: false, state: 'Assigned',  person: 'u-joel', due: D(-1), reporter: 'u-rey' },
    { id: 's9',  place: 'room-612',  system: 'sys-door',     problem: 'Not closing',  critical: false, state: 'Assigned',  person: 'u-rey',  due: D(5),  reporter: 'u-rey' },
    { id: 's10', place: 'room-805',  system: 'sys-light',    problem: 'Not working',  critical: false, state: 'Assigned',  person: 'u-rey',  due: D(5),  reporter: 'u-rey' },
    { id: 's11', place: 'room-512',  system: 'sys-ac',       problem: 'Noisy',        critical: false, state: 'Verified',  person: 'u-joel', due: D(3),  reporter: 'u-joel' },
    { id: 's12', place: 'm-stp-blower', system: 'sys-water', problem: 'Noisy',        critical: false, state: 'New',       person: null,     due: D(0),  reporter: 'u-dan' },
    { id: 's13', place: 'm-chiller-1', system: 'sys-chiller', problem: 'Leaking',     critical: false, state: 'Assigned',  person: 'u-dan',  due: D(-2), reporter: 'u-ed' }
  ];
  snags.forEach(function (s) {
    s.type = 'snag';
    s.history = [{ at: 'seed', move: 'Report', by: s.reporter, state: 'New' }];
    if (s.state !== 'New') {
      s.history.push({ at: 'seed', move: 'Assign', by: 'u-dino', state: 'Assigned', person: s.person });
    }
    if (s.state === 'Completed' || s.state === 'Verified') {
      s.history.push({ at: 'seed', move: 'Start', by: s.person, state: 'In Progress' });
      s.history.push({ at: 'seed', move: 'Done', by: s.person, state: 'Completed' });
    }
    if (s.state === 'Verified') {
      s.history.push({ at: 'seed', move: 'Check', by: 'u-dino', state: 'Verified' });
    }
  });

  // ---- Tests (gate-by-gate, per 02 section 6) ------------------------------
  // Keep every test in SEED.testsAll. The "notDone" list follows section 6.
  const T = (gate, name, critical, state, due, source) => ({
    id: 't-' + gate + '-' + name.toLowerCase().replace(/[^a-z0-9]+/g, '-'),
    type: 'test',
    gate: gate, name: name, system: source || null,
    critical: !!critical, state: state, due: D(due),
    history: [{ at: 'seed', move: 'Add', by: 'u-ed', state: 'Planned' }]
  });
  const testsAll = [
    // Fire (14)
    T('fire','Fire pump test',true,'Failed',-4,'sys-fire'),
    T('fire','Jockey pump test',false,'Accepted',-6,'sys-fire'),
    T('fire','Hydrant flow test',false,'Accepted',-7,'sys-fire'),
    T('fire','Standpipe test',false,'Accepted',-7,'sys-fire'),
    T('fire','Sprinkler test low floors',false,'Accepted',-6,'sys-fire'),
    T('fire','Sprinkler test high floors',false,'Accepted',-5,'sys-fire'),
    T('fire','Alarm test',true,'Planned',+15,'sys-fire'),
    T('fire','Detector test',false,'Accepted',-3,'sys-fire'),
    T('fire','Smoke control test',true,'Planned',+15,'sys-fire'),
    T('fire','Stair pressure test',false,'Accepted',-3,'sys-fire'),
    T('fire','Emergency light test',false,'Accepted',-2,'sys-fire'),
    T('fire','Exit sign test',false,'Accepted',-2,'sys-fire'),
    T('fire','Kitchen hood test',false,'Accepted',-1,'sys-fire'),
    T('fire','Fire door test',false,'Accepted',-1,'sys-fire'),
    // Power (18): all Accepted
    T('power','Transformer test',false,'Accepted',-5,'sys-power'),
    T('power','Main switchgear test',false,'Accepted',-5,'sys-power'),
    T('power','Generator 1 test',false,'Accepted',-5,'sys-power'),
    T('power','Generator 2 test',false,'Accepted',-4,'sys-power'),
    T('power','Transfer switch test',false,'Accepted',-4,'sys-power'),
    T('power','Full power failure test',false,'Accepted',-3,'sys-power'),
    T('power','UPS test',false,'Accepted',-3,'sys-power'),
    T('power','Earthing test',false,'Accepted',-3,'sys-power'),
    T('power','Lightning protection test',false,'Accepted',-2,'sys-power'),
    T('power','Busway test',false,'Accepted',-2,'sys-power'),
    T('power','Panel test low floors',false,'Accepted',-2,'sys-light'),
    T('power','Panel test high floors',false,'Accepted',-2,'sys-light'),
    T('power','Cable insulation test',false,'Accepted',-1,'sys-power'),
    T('power','Lighting control test',false,'Accepted',-1,'sys-light'),
    T('power','Socket test',false,'Accepted',-1,'sys-light'),
    T('power','Power meter test',false,'Accepted',-1,'sys-power'),
    T('power','Capacitor bank test',false,'Accepted',0,'sys-power'),
    T('power','Fuel system test',false,'Accepted',0,'sys-power'),
    // Water (12): 9 done, Water pump Passed due today, two Planned +15
    T('water','Water pump test',false,'Passed',0,'sys-water'),
    T('water','Booster pump test',false,'Accepted',-5,'sys-water'),
    T('water','Tank test',false,'Accepted',-5,'sys-water'),
    T('water','Pipe pressure test',false,'Accepted',-4,'sys-water'),
    T('water','Hot water test',false,'Planned',+15,'sys-water'),
    T('water','Water quality test',false,'Accepted',-3,'sys-water'),
    T('water','STP test',false,'Planned',+15,'sys-water'),
    T('water','Drainage test',false,'Accepted',-2,'sys-water'),
    T('water','Grease trap test',false,'Accepted',-2,'sys-water'),
    T('water','Storm drain test',false,'Accepted',-1,'sys-water'),
    T('water','Pool system test',false,'Accepted',-1,'sys-water'),
    T('water','Water meter test',false,'Accepted',0,'sys-water'),
    // Cooling. Air balance runs floor-by-floor across floors 5-19 (15 tests);
    // floors 5-6 are the 2-floors step, the rest roll to soft open.
    T('cooling','Chiller 1 test',false,'Accepted',-5,'sys-chiller'),
    T('cooling','Chiller 2 test',false,'Accepted',-5,'sys-chiller'),
    T('cooling','Chiller run test',false,'Planned',+15,'sys-chiller'),
    T('cooling','Cooling tower test',false,'Accepted',-4,'sys-chiller'),
    T('cooling','Chilled water pump test',false,'Accepted',-4,'sys-chiller'),
    T('cooling','Condenser pump test',false,'Accepted',-3,'sys-chiller'),
    T('cooling','Chilled water balance',false,'Accepted',-3,'sys-chiller'),
    T('cooling','Lobby air handler test',false,'Accepted',-2,'sys-chiller'),
    T('cooling','Ballroom air handler test',false,'Accepted',-2,'sys-chiller'),
    T('cooling','Kitchen exhaust test',false,'Accepted',-1,'sys-chiller'),
    T('cooling','Toilet exhaust test',false,'Planned',+15,'sys-ac'),
    T('cooling','Room AC run test',false,'Planned',+15,'sys-ac'),
    T('cooling','HZ heat pump test',false,'Planned',+15,'sys-chiller'),
    T('cooling','Air balance floor 5',false,'Accepted',-4,'sys-ac'),
    T('cooling','Air balance floor 6',false,'Accepted',-4,'sys-ac'),
    T('cooling','Air balance floor 7',false,'Accepted',-3,'sys-ac'),
    T('cooling','Air balance floor 8',false,'Accepted',-3,'sys-ac'),
    T('cooling','Air balance floor 9',false,'Planned',-3,'sys-ac'),
    T('cooling','Air balance floor 10',false,'Planned',-3,'sys-ac'),
    T('cooling','Air balance floor 11',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 12',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 13',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 14',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 15',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 16',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 17',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 18',false,'Planned',+15,'sys-ac'),
    T('cooling','Air balance floor 19',false,'Planned',+15,'sys-ac'),
    // Lifts (4): 3 done, Service lift critical Planned, due -2, can wait
    T('lifts','Guest lift 1 test',false,'Accepted',-5,'sys-lift'),
    T('lifts','Guest lift 2 test',false,'Accepted',-5,'sys-lift'),
    T('lifts','Fire lift test',false,'Accepted',-4,'sys-lift'),
    T('lifts','Service lift test',true,'Planned',-2,'sys-lift')
  ];
  // Mark the Service lift as can-wait per section 6
  testsAll.forEach(function (t) {
    if (t.id === 't-lifts-service-lift-test') t.canWait = true;
    // Give the floor tests their floor so they count per-floor
    var m = /Air balance floor (\d+)/.exec(t.name);
    if (m) t.floor = parseInt(m[1], 10);
  });

  // ---- Rooms --------------------------------------------------------------
  // Floors 5-18 have 25 rooms each; floor 19 has 7 (penthouse strip).
  // Release counts are pulled from the earlier 8-floor sample and scaled up
  // so the "progress climbs the tower" look is preserved: 5-6 are the two
  // floors being readied first, 7-10 are in various stages behind them, and
  // 11-19 are not yet in play.
  const RELEASE_ORDER = [3, 4, 9, 10, 2, 5, 8, 11, 1, 6, 7, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25];
  const releasedCount = { 5: 20, 6: 22, 7: 18, 8: 10, 9: 4, 10: 0 };
  const rooms = [];
  // A room's `constructionStage` is the per-room baseline for the
  // Progress compute (stage 7, 2026-12-27). It is seeded from the
  // floor's intended stage, then individual room records (released,
  // repair, open snag) move it. Removing the seed's floor-level
  // override lets stageFromRecords read the floor straight from the
  // room records instead of falling back to a sticky-floorStages hint.
  const floorStageMap = window.PROPERTY.floorStages || {};
  function floorBaseline(floor) {
    if (!window.PROPERTY.floorBuilt(floor)) return 0;
    var v = floorStageMap[floor];
    return (v === undefined) ? 0 : v;
  }
  window.PROPERTY.floors.forEach(function (floor) {
    var rpf = window.PROPERTY.roomsPerFloor(floor);
    var baseline = floorBaseline(floor);
    for (var r = 1; r <= rpf; r++) {
      var id = 'room-' + (floor * 100 + r);
      rooms.push({
        id: id, type: 'room', floor: floor, number: floor * 100 + r,
        state: 'Inspection Required',
        constructionStage: baseline,
        due: D(floor === 5 || floor === 6 ? 15 : 29),
        history: [{ at: 'seed', move: 'Add', by: 'u-dino', state: 'Inspection Required' }]
      });
    }
  });
  // Mark released per floor
  Object.keys(releasedCount).forEach(function (f) {
    var floor = parseInt(f, 10);
    var want = releasedCount[floor];
    for (var i = 0; i < want; i++) {
      var r = RELEASE_ORDER[i];
      var id = 'room-' + (floor * 100 + r);
      var room = rooms.find(function (x) { return x.id === id; });
      if (room) {
        room.state = 'Released';
        room.history.push({ at: 'seed', move: 'Release', by: 'u-cora', state: 'Released' });
      }
    }
  });
  // Room 507 Ready for Inspection (per section 6)
  var r507 = rooms.find(function (x) { return x.id === 'room-507'; });
  if (r507) { r507.state = 'Ready for Inspection'; r507.history.push({ at: 'seed', move: 'Ready', by: 'u-dino', state: 'Ready for Inspection' }); }
  // Rooms 706, 707 Repair In Progress with no open snag
  ['room-706', 'room-707'].forEach(function (id) {
    var rr = rooms.find(function (x) { return x.id === id; });
    if (rr) { rr.state = 'Repair In Progress'; rr.history.push({ at: 'seed', move: 'Snags found', by: 'u-dino', state: 'Repair In Progress' }); }
  });
  // Rooms with open snags → Repair In Progress
  snags.forEach(function (s) {
    if (/^room-/.test(s.place) && s.state !== 'Closed') {
      var rr = rooms.find(function (x) { return x.id === s.place; });
      if (rr && rr.state === 'Inspection Required') {
        rr.state = 'Repair In Progress';
        rr.history.push({ at: 'seed', move: 'Snags found', by: 'u-dino', state: 'Repair In Progress' });
      }
    }
  });

  // ---- Public areas --------------------------------------------------------
  const areas = window.PROPERTY.publicAreas.map(function (a) {
    var state = 'Inspection Required';
    var due = D(15);
    var canWait = false;
    if (a.id === 'area-boh' || a.id === 'area-corridor') { state = 'Released'; }
    else if (a.id !== 'area-lobby') { due = D(29); canWait = true; } // Kitchen/Ballroom/Pool can wait
    var rec = {
      id: a.id, type: 'area', name: a.name, state: state, due: due, kind: 'area',
      history: [{ at: 'seed', move: 'Add', by: 'u-dino', state: 'Inspection Required' }]
    };
    if (canWait) rec.canWait = true;
    return rec;
  });

  // ---- Permits (14) --------------------------------------------------------
  const permits = [
    { id: 'p-fire',     name: 'Fire certificate (FSIC)',    office: 'Bureau of Fire Protection',    state: 'Inspection', critical: true,  due: D(-3) },
    { id: 'p-occ',      name: 'Occupancy permit',           office: 'Local building official',       state: 'To apply',   critical: false, due: D(15), after: 'p-fire' },
    { id: 'p-bus',      name: 'Business permit',            office: 'City or municipality',          state: 'To apply',   critical: false, due: D(15), after: 'p-fire' },
    { id: 'p-san',      name: 'Sanitary permit',            office: 'Local health office',           state: 'Checked',    critical: false, due: D(-2) },
    { id: 'p-lift',     name: 'Elevator permit',            office: 'DOLE',                          state: 'To apply',   critical: false, due: D(15) },
    { id: 'p-boiler',   name: 'Boiler permit',              office: 'DOLE',                          state: 'Checked',    critical: false, due: D(-5) },
    { id: 'p-pressure', name: 'Pressure vessel permit',     office: 'DOLE',                          state: 'Checked',    critical: false, due: D(-5) },
    { id: 'p-gen',      name: 'Generator engine permit',    office: 'DOLE',                          state: 'Checked',    critical: false, due: D(-5) },
    { id: 'p-elec',     name: 'Electrical inspection',      office: 'DOLE or building official',     state: 'Checked',    critical: false, due: D(-3) },
    { id: 'p-air',      name: 'Generator air permit',       office: 'DENR-EMB',                      state: 'Checked',    critical: false, due: D(-3) },
    { id: 'p-dis',      name: 'Discharge permit',           office: 'DENR-EMB',                      state: 'Issued',     critical: false, due: D(10) },
    { id: 'p-haz',      name: 'Hazardous waste ID',         office: 'DENR-EMB',                      state: 'Checked',    critical: false, due: D(-5) },
    { id: 'p-pco',      name: 'Pollution control officer',  office: 'DENR-EMB',                      state: 'Checked',    critical: false, due: D(-5) },
    { id: 'p-ecc',      name: 'Environmental certificate',  office: 'DENR-EMB',                      state: 'Checked',    critical: false, due: D(-5) }
  ];
  permits.forEach(function (p) { p.type = 'permit'; p.history = [{ at: 'seed', move: 'Add', by: 'u-faye', state: 'To confirm' }, { at: 'seed', move: 'Needed', by: 'u-sam', state: 'To apply' }]; });

  // ---- Posts (14 for 2-floors step) ---------------------------------------
  const posts = [];
  // 62/68 for 2 floors: 4 Open since -8 (not critical), 2 due +15, 12 due +29 can-wait.
  // Keep it simple: make 68 total, 62 Trained, 4 Open since -8, 2 Open due +15, 12 Open due +29 can-wait.
  for (var i = 1; i <= 62; i++) posts.push({ id: 'post-' + i, type: 'post', name: 'Team post ' + i, team: 'maintenance', start: D(-10), state: 'Trained' });
  for (var i = 63; i <= 66; i++) posts.push({ id: 'post-' + i, type: 'post', name: 'Team post ' + i, team: 'maintenance', start: D(-8), state: 'Open', due: D(-8) });
  for (var i = 67; i <= 68; i++) posts.push({ id: 'post-' + i, type: 'post', name: 'Team post ' + i, team: 'operations', start: D(15), state: 'Open', due: D(15) });
  for (var i = 69; i <= 80; i++) posts.push({ id: 'post-' + i, type: 'post', name: 'Team post ' + i, team: 'operations', start: D(29), state: 'Open', due: D(29), canWait: true });
  posts.forEach(function (p) { p.history = [{ at: 'seed', move: 'Add', by: 'u-faye', state: 'Open' }]; if (p.state === 'Trained') p.history.push({ at: 'seed', move: 'Trained', by: 'u-dino', state: 'Trained' }); });

  // ---- Purchases ----------------------------------------------------------
  const purchases = [
    { id: 'pu-pump-seals',   type: 'purchase', item: 'Pump seals',  qty: 4,  cost: 1200,  state: 'Requested', by: 'u-ed',   neededBy: D(5)  },
    { id: 'pu-light-driver', type: 'purchase', item: 'Light drivers', qty: 20, cost: 8000, state: 'Approved', by: 'u-dino', neededBy: D(10) },
    { id: 'pu-door-closers', type: 'purchase', item: 'Door closers', qty: 6, cost: 3000, state: 'Approved', by: 'u-dino', neededBy: D(10) }
  ];
  purchases.forEach(function (p) { p.history = [{ at: 'seed', move: 'Ask', by: p.by, state: 'Requested' }]; if (p.state === 'Approved') p.history.push({ at: 'seed', move: 'Approve', by: 'u-ben', state: 'Approved' }); });

  // ---- Decisions ----------------------------------------------------------
  const decisions = [
    { id: 'd-1', type: 'decision', question: 'Service lift test can wait', by: 'u-cora', state: 'Approved', reason: 'retest after opening approved', due: D(-1) },
    { id: 'd-2', type: 'decision', question: 'Open floors 5 and 6',       by: 'u-ben',  state: 'Waiting',  reason: 'ready after rooms',      due: D(5) },
    { id: 'd-3', type: 'decision', question: 'Replace chiller controller', by: 'u-ben',  state: 'Waiting',  reason: 'cost above limit',       due: D(7) }
  ];

  // ---- Files (handover). 02 section 6:
  //   2-floors: 48 done of 70 (48 Filed + 3 Checked + 3 Received + 16 Missing due +15)
  //   soft open: 48 done of 120 (add 50 Missing due +29 can wait)
  const files = [];
  for (var i = 1; i <= 48; i++)   files.push({ id: 'f-' + i, type: 'file', name: 'Document ' + i, kind: 'manual', state: 'Filed',    dept: i % 2 ? 'maintenance' : 'operations', due: D(-5) });
  for (var i = 49; i <= 51; i++)  files.push({ id: 'f-' + i, type: 'file', name: 'Document ' + i, kind: 'manual', state: 'Checked',  dept: i === 49 ? 'maintenance' : 'operations', due: D(10) });
  for (var i = 52; i <= 54; i++)  files.push({ id: 'f-' + i, type: 'file', name: 'Document ' + i, kind: 'manual', state: 'Received', dept: i === 52 ? 'maintenance' : 'operations', due: D(10) });
  for (var i = 55; i <= 70; i++)  files.push({ id: 'f-' + i, type: 'file', name: 'Document ' + i, kind: 'manual', state: 'Missing',  dept: i % 2 ? 'maintenance' : 'operations', due: D(15) });
  for (var i = 71; i <= 120; i++) files.push({ id: 'f-' + i, type: 'file', name: 'Document ' + i, kind: 'manual', state: 'Missing',  dept: i % 2 ? 'maintenance' : 'operations', due: D(29), canWait: true });
  // Named "Chiller manual" (Checked), for the Admin screen's Files row.
  var chManual = files[48]; // f-49, Checked
  if (chManual) chManual.name = 'Chiller manual';
  files.forEach(function (f) {
    f.history = [{ at: 'seed', move: 'Add', by: 'u-faye', state: 'Missing' }];
    if (['Received', 'Checked', 'Filed'].indexOf(f.state) >= 0) f.history.push({ at: 'seed', move: 'Received', by: 'u-faye', state: 'Received' });
    if (['Checked', 'Filed'].indexOf(f.state) >= 0)             f.history.push({ at: 'seed', move: 'Check',    by: 'u-dino', state: 'Checked' });
    if (f.state === 'Filed')                                    f.history.push({ at: 'seed', move: 'File',     by: 'u-faye', state: 'Filed' });
  });

  // ---- Roof-deck plant items (2026-12-24) ---------------------------------
  // Each seed item from PROPERTY.roofDeck becomes a plant-item record; the
  // "+" affordance on the roof deck adds more at runtime via DB.create.
  const plantItems = (window.PROPERTY.roofDeck || []).map(function (it, i) {
    return {
      id: it.id,
      type: 'plant-item',
      name: it.name,
      short: it.short || it.name,
      location: 'roof-deck',
      state: 'Installed',
      history: [{ at: 'seed', move: 'Add', by: 'u-ed', state: 'Installed' }]
    };
  });

  // ---- Punchlist records (stage 6, 2026-12-27) ----------------------------
  // The sample used to seed no punchlists, so stageFromRecords never saw
  // the Complete / In-progress signals. Floors 8 and 9 now have real
  // inspection activity: 8 has mostly Complete punchlists on its
  // finishes (reads Fittings); 9 has Complete plus In-progress
  // punchlists (reads Finishes). The inspector is u-dino per section 6;
  // results and custom stay empty because this is a baseline only.
  const punchlists = [];
  function seedPunchlist(roomId, state, inspector) {
    punchlists.push({
      id: 'pl-seed-' + roomId,
      type: 'punchlist',
      roomId: roomId,
      set: 'room',
      inspector: inspector || 'u-dino',
      state: state,
      results: {},
      custom: [],
      history: [
        { at: 'seed', move: 'Start', by: inspector || 'u-dino', state: 'In progress' }
      ].concat(state === 'Complete'
        ? [{ at: 'seed', move: 'Finish', by: inspector || 'u-dino', state: 'Complete' }]
        : [])
    });
  }
  // Floor 8: 10 Complete punchlists on the un-released rooms in RELEASE_ORDER
  // positions 11-20 (rooms 7, 12-20). 10 released + 10 Complete = 20 at
  // stage ≥ 3, which is a clear majority of 25 → Fittings. Note:
  // room-812 is one of the 10 Complete rooms AND carries the sample's
  // one open critical snag (s1), so the Punchlist view paints it
  // Safety-red and stageFromRecords drops its contribution back to
  // Finishes — the floor compute still lands on Fittings.
  const f8Complete = RELEASE_ORDER.slice(10, 20);
  f8Complete.forEach(function (r) { seedPunchlist('room-' + (8 * 100 + r), 'Complete'); });
  // Floor 9: 5 Complete + 10 In-progress. 4 released + 5 Complete = 9 at
  // stage ≥ 3 (not a majority), but 4 + 5 + 10 = 19 at stage ≥ 2 → Finishes.
  const f9Complete = RELEASE_ORDER.slice(4, 9);
  const f9InProg = RELEASE_ORDER.slice(9, 19);
  f9Complete.forEach(function (r) { seedPunchlist('room-' + (9 * 100 + r), 'Complete'); });
  f9InProg.forEach(function (r) { seedPunchlist('room-' + (9 * 100 + r), 'In progress'); });
  // Floor 10: 13 In-progress punchlists. 13/25 > 50% → Finishes.
  const f10InProg = RELEASE_ORDER.slice(0, 13);
  f10InProg.forEach(function (r) { seedPunchlist('room-' + (10 * 100 + r), 'In progress'); });

  // ---- Return everything with sample:true ---------------------------------
  const all = [].concat(snags, testsAll, rooms, areas, permits, posts, purchases, decisions, files, plantItems, punchlists);
  all.forEach(function (r) { r.sample = true; });
  return all;
})();
