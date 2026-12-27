// Sample Hotel settings. Per BUILDING.md + 02 section 6.
// All dates stored as "days from today" so the sample never goes stale.
// Clock anchor for the pack: 23 December 2026 (per 02 section 6).

// Sample Hotel building model, per Francis's 2026-12-24 update:
//   floors 5-18 have 25 rooms each
//   floor 19 has 7 rooms (penthouse)
//   roof deck carries the high-zone plant: potable booster pump, chilled
//     water make-up pump, overhead tank, HZ heat pumps. A "+" affordance
//     on the roof deck lets the user add more plant items later.
// Stage 2 switch. false (default from 2026-12-27): one person (the
// owner) sees everything, no sign-in, no position screens. true keeps
// the earlier sign-in and per-position flow working, so the user code
// never bitrots. See file 1 section 8 and test U08.
window.SHOW_USERS = false;

// Stage 3 — five construction stages (file 1 section 1 point 4). The
// solo home's Progress view colours each floor by where construction
// has reached: Not built → Services in → Closed up → Finishes →
// Fittings → Clean. A floor's current stage lives in PROPERTY.floorStages
// below; the sample mirrors "20 days to 2 floors", so the early floors
// are nearly done and 19 is still bare.
window.STAGES = [
  { id: 'services-in', label: 'Services in', color: '#5A3036' },
  { id: 'closed-up',   label: 'Closed up',   color: '#8A7A76' },
  { id: 'finishes',    label: 'Finishes',    color: '#8CC4E8' },
  { id: 'fittings',    label: 'Fittings',    color: '#F0A63A' },
  { id: 'clean',       label: 'Clean',       color: '#FFE9BF' }
];
window.NOT_BUILT = { id: 'not-built', label: 'Not built', color: '#2C171B' };

// Punchlist state colours (file 2 section 4). Safety is the only one
// that never shows as a bare red dot — it draws as the .stop component
// with the white border.
window.PUNCH_STATES = [
  { id: 'not-built', label: 'Not built', color: '#2C171B' },
  { id: 'inspect',   label: 'Inspect',   color: '#8A7A76' },
  { id: 'open',      label: 'Open',      color: '#F0A63A' },
  { id: 'verify',    label: 'Verify',    color: '#8CC4E8' },
  { id: 'clear',     label: 'Clear',     color: '#FFE9BF' },
  { id: 'safety',    label: 'Safety',    color: '#FF4B4B', outline: '#FFFFFF' }
];

// Nine cells sit under the building on the solo home: Power, Water,
// Fire, Lifts, Cooling, Permits, Team, Handover, More. Target labels
// come from target-screens-red.png; each links either to a gate (gid)
// or to a folder (folder).
window.HOME_CELLS = [
  { key: 'power',    label: 'Power',    gid: 'power' },
  { key: 'water',    label: 'Water',    gid: 'water' },
  { key: 'fire',     label: 'Fire',     gid: 'fire' },
  { key: 'lifts',    label: 'Lifts',    gid: 'lifts' },
  { key: 'cooling',  label: 'Cooling',  gid: 'cooling' },
  { key: 'permits',  label: 'Permits',  gid: 'permits' },
  { key: 'team',     label: 'Team',     gid: 'team' },
  { key: 'handover', label: 'Handover', gid: 'handover' },
  { key: 'more',     label: 'More',     folder: 'more' }
];

window.PROPERTY = {
  id: 'prop-sample-hotel',
  name: 'Sample Hotel',
  sample: true,
  timeZone: 'Asia/Manila',
  steps: [
    { id: 'floors-2',  label: '2 floors',     daysFromToday: 20, floors: [5, 6] },
    { id: 'soft-open', label: 'Soft opening', daysFromToday: 41, floors: 'all' }
  ],
  floors: [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19],
  roomsPerFloor: function (floor) { return floor === 19 ? 7 : 25; },
  // Per-floor construction stage index. 0..4 is Services in → Closed up
  // → Finishes → Fittings → Clean. Not-built floors are tracked in
  // floorsBuilt below, not here. floorStages is a baseline hint: the
  // compute leads where it has signal, and the baseline fills in where
  // it does not. Services in (0) is sticky until the compute clearly
  // shows the floor has climbed past Closed up.
  floorStages: {
    5: 4, 6: 4,
    7: 3, 8: 3,
    9: 2, 10: 2,
    11: 1, 12: 1, 13: 1,
    14: 0, 15: 0, 16: 0
  },
  // Which floors are physically built. A floor that is not built draws
  // as Not built (-1) regardless of records. The schedule leads until
  // the walls and services say otherwise; once a floor comes online,
  // set it true here and the records take over (stage 6, 2026-12-27).
  floorsBuilt: {
    5: true, 6: true, 7: true, 8: true, 9: true, 10: true,
    11: true, 12: true, 13: true, 14: true, 15: true, 16: true,
    17: false, 18: false, 19: false
  },
  floorBuilt: function (floor) {
    var m = this.floorsBuilt || {};
    return m[floor] !== false;
  },
  // Compute a floor's construction stage from the room records, with
  // a per-room stage derived from state + punchlist completion + open
  // snags, then aggregated across the floor by the majority rule:
  // the highest stage reached by more than half the rooms. Returns
  // undefined when no room on the floor carries any signal, so the
  // seed map stays authoritative for the un-touched top of the tower
  // (stage 5, file 1 section 11, 2026-12-27 follow-up).
  stageFromRecords: function (floor) {
    if (!window.DB || typeof window.DB.of !== 'function') return undefined;
    var rooms = window.DB.of('room').filter(function (r) { return r.floor === floor; });
    if (!rooms.length) return undefined;
    var allPunchlists = window.DB.of('punchlist');
    var allSnags = window.DB.of('snag');
    function roomStage(room) {
      if (room.state === 'Released') return 4;
      // An open snag or a room in Repair In Progress drags the per-room
      // stage down to Finishes (2) regardless of whether an earlier
      // punchlist landed Complete: the room is under active rework, so
      // it cannot be past the Finishes stage in the Progress reading,
      // matching how punchStateForRoom paints the same room on the
      // Punchlist view. Without this guard the two views disagree —
      // Punchlist shows a Safety stop, Progress counts Fittings.
      if (allSnags.some(function (s) { return s.place === room.id && s.state !== 'Closed'; })) return 2;
      if (room.state === 'Repair In Progress') return 2;
      if (allPunchlists.some(function (pl) { return pl.roomId === room.id && pl.state === 'Complete'; })) return 3;
      if (room.state === 'Ready for Inspection') return 3;
      if (allPunchlists.some(function (pl) { return pl.roomId === room.id && pl.state === 'In progress'; })) return 2;
      if (room.state === 'Inspection Required') return 1;
      return 0;
    }
    var stages = rooms.map(roomStage);
    if (!stages.some(function (s) { return s > 0; })) return undefined;
    var half = rooms.length / 2;
    for (var s = 4; s >= 0; s--) {
      var atOrAbove = stages.filter(function (x) { return x >= s; }).length;
      if (atOrAbove > half) return s;
    }
    return undefined;
  },
  // stageOf is the drawing's source of truth. floorBuilt gates it to
  // Not built; then the compute leads where it has signal; then the
  // seed baseline fills in. Services in is sticky until the compute
  // clearly shows finishes (stage 2 or above), so a floor that has
  // services in but no walls does not read as Closed up just because
  // its rooms were created with "Inspection Required".
  stageOf: function (floor) {
    if (!this.floorBuilt(floor)) return -1;
    var computed = (typeof this.stageFromRecords === 'function') ? this.stageFromRecords(floor) : undefined;
    var m = this.floorStages || {};
    var seed = (m[floor] === undefined) ? 1 : m[floor];
    if (seed === 0 && (computed === undefined || computed <= 1)) return 0;
    if (computed !== undefined) return computed;
    return seed;
  },
  publicAreas: [
    { id: 'area-lobby',    name: 'Lobby' },
    { id: 'area-kitchen',  name: 'Kitchen' },
    { id: 'area-ballroom', name: 'Ballroom' },
    { id: 'area-pool',     name: 'Pool' },
    { id: 'area-boh',      name: 'Back of house' },
    { id: 'area-corridor', name: 'Stairs and corridors' }
  ],
  machines: [
    { id: 'm-stp-blower',       name: 'STP blower',              system: 'sys-water' },
    { id: 'm-chiller-1',        name: 'Chiller 1',               system: 'sys-chiller' },
    { id: 'm-fire-pump',        name: 'Fire pump',               system: 'sys-fire' },
    { id: 'm-serv-lift',        name: 'Service lift',            system: 'sys-lift' },
    { id: 'm-gen-1',            name: 'Generator 1',             system: 'sys-power' },
    { id: 'm-wpump-1',          name: 'Water pump 1',            system: 'sys-water' },
    // Roof-deck plant (added 2026-12-24)
    { id: 'm-potable-booster',  name: 'Potable booster pump',    system: 'sys-water',   location: 'roof-deck' },
    { id: 'm-chw-makeup',       name: 'Chilled water make-up pump', system: 'sys-chiller', location: 'roof-deck' },
    { id: 'm-overhead-tank',    name: 'Overhead tank',           system: 'sys-water',   location: 'roof-deck' },
    { id: 'm-hz-heatpumps',     name: 'HZ heat pumps (high zone)', system: 'sys-chiller', location: 'roof-deck' }
  ],
  // Items pre-seeded onto the roof deck. The "+" affordance adds more at
  // runtime as plant-item records; seed items also render from this list
  // so building.js can draw the roof deck without reading the DB first.
  roofDeck: [
    { id: 'm-potable-booster', name: 'Potable booster pump',          short: 'Potable' },
    { id: 'm-chw-makeup',      name: 'Chilled water make-up pump',    short: 'CHW m/u' },
    { id: 'm-overhead-tank',   name: 'Overhead tank',                 short: 'OH tank' },
    { id: 'm-hz-heatpumps',    name: 'HZ heat pumps (high zone)',     short: 'HZ HP' }
  ],
  // Podium levels between the ground and the guest floors. Francis will
  // assign what sits on each later; building.js draws a "+" tile per row
  // so he can add equipment, zones or notes without touching code.
  podium: [
    { id: 'podium-l4', label: 'L4' },
    { id: 'podium-l3', label: 'L3' },
    { id: 'podium-gf', label: 'GF' }
  ],
  meters: [
    { id: 'meter-water',    name: 'Water meter',    due: '18:00' },
    { id: 'meter-electric', name: 'Electric meter', due: '18:00' }
  ],
  purchaseLimit: 50000,
  areas: [
    { manager: 'u-ben', floors: [5, 6, 7, 8], systems: [], publicAreas: [] }
  ]
};

// Pre-opening punchlists. Checks are grouped by trade: mechanical, electrical,
// plumbing, fire, data and locks, general. The functional checks marked with
// `ref` are shortened from the hotel's pre-punchlist library (PPC-<ref>, Rev 0),
// which holds the full wording. `system` decides who gets the snag when a check
// fails. `safety` makes that snag critical at first; the inspector can change it.
// `read` asks for a reading. The app sets no limits: they come from the approved
// drawings, specification and test procedures.
window.PUNCHLISTS = (function () {
  const c = function (key, label, system, ref, flags) { return Object.assign({ key: key, label: label, system: system, ref: ref || null }, flags || {}); };
  const SAFETY = { safety: true }, READ = { read: true };
  return {
    room: { label: 'Guest room', groups: [
      { group: 'General', items: [
        c('door-close',    'Door closes and latches',              'sys-door'),
        c('door-lock',     'Lock and card reader work',            'sys-door'),
        c('door-number',   'Room number plate installed',          'sys-finish'),
        c('door-peephole', 'Peephole clear',                       'sys-door'),
        c('paint',         'Paint even, no touch-ups',             'sys-finish'),
        c('floor-clean',   'Floor clean, no bubbles',              'sys-finish'),
        c('mirrors',       'Mirrors clean, no chips',              'sys-finish')
      ]},
      { group: 'Mechanical', items: [
        c('ac-cold',       'AC blows cold on set',                 'sys-ac'),
        c('ac-controls',   'AC controls respond',                  'sys-ac'),
        c('ac-quiet',      'AC not noisy',                         'sys-ac'),
        c('ac-no-leak',    'AC not leaking',                       'sys-ac'),
        c('m-fan-speeds',  'Fan coil runs at every speed',         'sys-ac', 'GRM-016'),
        c('m-condensate',  'Condensate drains in a water pour test', 'sys-ac', 'GRM-017'),
        c('m-fresh-air',   'Fresh air reaches the room',           'sys-ac', 'GRM-019'),
        c('m-exhaust',     'Bathroom exhaust fan extracts',        'sys-ac', 'GRB-016'),
        c('m-access',      'Access panels open at valves and fan coil', 'sys-ac', 'GEN-014')
      ]},
      { group: 'Electrical', items: [
        c('lights-all',    'All lights work',                      'sys-light'),
        c('switches',      'All switches work',                    'sys-light'),
        c('sockets',       'All sockets work and plated',          'sys-light'),
        c('bedside-lamp',  'Bedside lamps work',                   'sys-light'),
        c('e-keycard',     'Key card cuts and keeps the right circuits', 'sys-light', 'GRM-013'),
        c('e-polarity',    'Socket and USB polarity correct',      'sys-light', 'GRM-014', SAFETY),
        c('e-rcd',         'RCD trip and insulation tests recorded', 'sys-light', 'GRM-015', SAFETY),
        c('e-bath',        'Bathroom lights, demister and shaver outlet work', 'sys-light', 'GRB-014'),
        c('e-earth',       'Bathroom earthing tested',             'sys-light', 'GRB-015', SAFETY),
        c('e-labels',      'Circuits labelled',                    'sys-light', 'GEN-016')
      ]},
      { group: 'Plumbing', items: [
        c('hot-cold',      'Hot and cold taps OK',                 'sys-plumbing'),
        c('shower',        'Shower flow and drain OK',             'sys-plumbing'),
        c('toilet-flush',  'Toilet flushes cleanly',               'sys-plumbing'),
        c('no-leak',       'No visible leaks',                     'sys-plumbing'),
        c('p-flood',       'Flood test passed before tiling',      'sys-plumbing', 'GRB-001'),
        c('p-pressure',    'Pipe pressure test passed before closing', 'sys-plumbing', 'GRB-002'),
        c('p-leak15',      'No leak after 15 minutes of use',      'sys-plumbing', 'GRB-003'),
        c('p-hot-time',    'Hot water reaches the furthest outlet', 'sys-plumbing', 'GRB-004', READ),
        c('p-flow',        'Cold flow and pressure adequate',      'sys-plumbing', 'GRB-005', READ),
        c('p-mixer',       'Mixer sides, limit and diverter correct', 'sys-plumbing', 'GRB-006'),
        c('p-drain',       'Floor drain runs, no ponding',         'sys-plumbing', 'GRB-007')
      ]},
      { group: 'Fire', items: [
        c('smoke-detector','Smoke detector tested',                'sys-fire', null, SAFETY),
        c('sprinkler',     'Sprinkler head clear',                 'sys-fire', null, SAFETY),
        c('fire-exit-sign','Fire exit map on door',                'sys-fire', null, SAFETY),
        c('f-panel',       'Detector signal reaches the fire panel', 'sys-fire', 'GRM-020', SAFETY),
        c('f-sounder',     'Alarm heard or seen in the room',      'sys-fire', 'GRM-022', SAFETY)
      ]},
      { group: 'Data and locks', items: [
        c('d-lock',        'Deadbolt and privacy lock work',       'sys-door', 'GRM-024'),
        c('d-tv',          'TV, data and phone tested',            'sys-light', 'GRM-025'),
        c('d-panel',       'Room control panel responds',          'sys-light', 'GRM-026'),
        c('d-cord',        'Bathroom emergency cord tested',       'sys-light', 'GRB-017', SAFETY)
      ]}
    ]},
    area: { label: 'Public area', groups: [
      { group: 'Mechanical', items: [
        c('a-ac',          'Air conditioning steady, no drips',    'sys-chiller', 'PUB-007')
      ]},
      { group: 'Electrical', items: [
        c('a-power',       'Permanent power on',                   'sys-power', 'GEN-015'),
        c('a-lights',      'All lighting scenes work',             'sys-light', 'PUB-006'),
        c('a-labels',      'Circuits labelled',                    'sys-light', 'GEN-016')
      ]},
      { group: 'Plumbing', items: [
        c('a-water',       'Water points tested and leak-free',    'sys-plumbing', 'PUB-010')
      ]},
      { group: 'Fire', items: [
        c('a-fire',        'Alarm and sprinklers tested',          'sys-fire', 'PUB-008', SAFETY),
        c('a-exit',        'Emergency lights and exit signs on battery', 'sys-fire', 'COR-006', SAFETY),
        c('a-hose',        'Hose reels and extinguishers in place', 'sys-fire', 'COR-008', SAFETY),
        c('a-covered',     'Fire devices not covered or painted',  'sys-fire', 'GEN-017', SAFETY)
      ]},
      { group: 'Data and locks', items: [
        c('a-data',        'CCTV, Wi-Fi and sound tested',         'sys-light', 'PUB-009')
      ]}
    ]},
    pump: { label: 'Pump, tank or chiller', groups: [
      { group: 'Mechanical', items: [
        c('u-base',        'On its base, isolators set',           'own', 'MPR-001'),
        c('u-precom',      'Rotation, alignment and flushing recorded', 'own', 'MPR-002'),
        c('u-pressure',    'Pipework pressure test recorded',      'own', 'MPR-003'),
        c('u-pipes',       'Pipes insulated and labelled',         'own', 'MPR-004'),
        c('u-valves',      'Valves tagged, chart displayed',       'own', 'MPR-005'),
        c('u-tag',         'Nameplate visible, asset tag on',      'own', 'MPR-006'),
        c('u-gauges',      'Gauges installed and readable',        'own', 'MPR-007', READ),
        c('u-start',       'Start-up test recorded',               'own', 'MPR-008')
      ]},
      { group: 'Electrical', items: [
        c('u-panel',       'Panel labelled, interlocks tested',    'own', 'MPR-011', SAFETY)
      ]},
      { group: 'Plumbing', items: [
        c('u-tank',        'Water tank cleaned, sample result attached', 'own', 'MPR-009')
      ]},
      { group: 'Data and locks', items: [
        c('u-bms',         'BMS points reporting',                 'own', 'MPR-012')
      ]}
    ]},
    heatpump: { label: 'Heat pump', groups: [
      { group: 'Mechanical', items: [
        c('h-base',        'On its plinth, isolators set',         'own', 'HPR-002'),
        c('h-clear',       'Airflow and service space clear',      'own', 'HPR-003'),
        c('h-gas',         'Refrigerant leak and pressure tests recorded', 'own', 'HPR-005'),
        c('h-condensate',  'Condensate drains, no ponding',        'own', 'HPR-009'),
        c('h-expansion',   'Expansion vessel pre-charge recorded', 'own', 'HPR-013', READ),
        c('h-relief',      'Relief valves fitted, discharge safe', 'own', 'HPR-014', SAFETY),
        c('h-flow',        'Flow switch stops the unit',           'own', 'HPR-016', SAFETY),
        c('h-pumps',       'Pumps run, duty and standby change over', 'own', 'HPR-018'),
        c('h-start',       'Maker start-up readings recorded',     'own', 'HPR-025', READ),
        c('h-control',     'Setpoint, staging and defrost shown',  'own', 'HPR-026'),
        c('h-noise',       'Noise and vibration acceptable',       'own', 'HPR-031', READ)
      ]},
      { group: 'Electrical', items: [
        c('h-isolator',    'Lockable isolator and earthing done',  'own', 'HPR-022', SAFETY),
        c('h-cables',      'Insulation, earth and phase rotation tested', 'own', 'HPR-023', SAFETY),
        c('h-trips',       'Pressure, flow and phase trips tested', 'own', 'HPR-024', SAFETY)
      ]},
      { group: 'Plumbing', items: [
        c('h-tank-temp',   'Tank outlet temperature held',         'own', 'HPR-028', READ),
        c('h-disinfect',   'Anti-legionella cycle demonstrated',   'own', 'HPR-027', SAFETY)
      ]},
      { group: 'Data and locks', items: [
        c('h-alarm',       'Fault alarm reaches a staffed point',  'own', 'HPR-030')
      ]}
    ]},
    electrical: { label: 'Generator or panel', groups: [
      { group: 'Electrical', items: [
        c('g-torque',      'Terminations torqued, covers fitted',  'own', 'ELR-001', SAFETY),
        c('g-tests',       'Insulation, earth and relay tests recorded', 'own', 'ELR-002', SAFETY),
        c('g-labels',      'Single-line diagram and labels up',    'own', 'ELR-003'),
        c('g-load',        'Load bank and fuel tests recorded',    'own', 'ELR-004'),
        c('g-transfer',    'Automatic transfer works',             'own', 'ELR-004', SAFETY),
        c('g-safety',      'Mats, danger signs and tools in place', 'own', 'ELR-006', SAFETY)
      ]},
      { group: 'Fire', items: [
        c('g-fire',        'Fire detection tested',                'sys-fire', 'ELR-008', SAFETY)
      ]}
    ]},
    firepump: { label: 'Fire pump', groups: [
      { group: 'Fire', items: [
        c('w-flow',        'Pumps acceptance-tested, flow recorded', 'own', 'FPR-001', { safety: true, read: true }),
        c('w-water',       'Fire water stored, level shown',       'own', 'FPR-002', { safety: true, read: true }),
        c('w-valves',      'Alarm and zone valves monitored',      'own', 'FPR-003', SAFETY),
        c('w-hydro',       'Sprinkler pressure test certified',    'own', 'FPR-004', SAFETY),
        c('w-signal',      'Pump signals reach the fire panel',    'own', 'FPR-005', SAFETY)
      ]},
      { group: 'Electrical', items: [
        c('w-power',       'Protected supply, diesel and batteries ready', 'own', 'FPR-006', SAFETY)
      ]}
    ]},
    lift: { label: 'Lift', groups: [
      { group: 'Mechanical', items: [
        c('l-level',       'Car stops level at every floor',       'own', 'LFT-002', { safety: true, read: true }),
        c('l-doors',       'Doors reopen on contact',              'own', 'LFT-003', SAFETY),
        c('l-pit',         'Machine room and pit clean, dry, lit', 'own', 'LFT-008')
      ]},
      { group: 'Electrical', items: [
        c('l-power',       'Runs on emergency power as designed',  'own', 'LFT-006', SAFETY)
      ]},
      { group: 'Fire', items: [
        c('l-recall',      'Fire recall works',                    'own', 'LFT-005', SAFETY)
      ]},
      { group: 'Data and locks', items: [
        c('l-phone',       'Car phone reaches a person',           'own', 'LFT-004', SAFETY),
        c('l-cert',        'Inspection certificate issued',        'own', 'LFT-007', SAFETY)
      ]}
    ]}
  };
})();

// System → department → gate (from 02 section 2)
window.SYSTEMS = {
  'sys-ac':       { name: 'Room AC',             short: 'AC',       dept: 'maintenance', gate: 'cooling' },
  'sys-chiller':  { name: 'Chillers',            short: 'chiller',  dept: 'operations',  gate: 'cooling' },
  'sys-light':    { name: 'Lights and sockets',  short: 'light',    dept: 'maintenance', gate: 'power' },
  'sys-power':    { name: 'Main power',          short: 'power',    dept: 'operations',  gate: 'power' },
  'sys-plumbing': { name: 'Room plumbing',       short: 'plumbing', dept: 'maintenance', gate: 'water' },
  'sys-water':    { name: 'Water and sewage',    short: 'water',    dept: 'operations',  gate: 'water' },
  'sys-fire':     { name: 'Fire',                short: 'fire',     dept: 'operations',  gate: 'fire' },
  'sys-lift':     { name: 'Lifts',               short: 'lift',     dept: 'maintenance', gate: 'lifts' },
  'sys-door':     { name: 'Doors',               short: 'door',     dept: 'maintenance', gate: null },
  'sys-finish':   { name: 'Paint and finishes',  short: 'paint',    dept: 'maintenance', gate: null },
  'sys-unknown':  { name: 'Not sure',            short: 'unsorted', dept: 'unsorted',    gate: null }
};

// 10 opening gates (02 section 5)
window.GATES = [
  { id: 'fire',     name: 'Fire',     place: 'basement' },
  { id: 'power',    name: 'Power',    place: 'basement' },
  { id: 'water',    name: 'Water',    place: 'basement' },
  { id: 'cooling',  name: 'Cooling',  place: 'roof' },
  { id: 'lifts',    name: 'Lifts',    place: 'shaft' },
  { id: 'rooms',    name: 'Rooms',    place: 'windows' },
  { id: 'areas',    name: 'Areas',    place: 'lower' },
  { id: 'permits',  name: 'Permits',  place: 'slip' },
  { id: 'team',     name: 'Team',     place: 'slip' },
  { id: 'handover', name: 'Handover', place: 'slip' }
];

// People (sample). Every tap on a Position opens as this sample person. The App
// Owner can add, move and close accounts; db.js lays those changes over this list.
window.PEOPLE = [
  { id: 'u-owner', name: 'Owner', position: 'app-owner',            dept: null },
  { id: 'u-ana',  name: 'Ana',  position: 'chief-engineer',         dept: null },
  { id: 'u-ben',  name: 'Ben',  position: 'area-manager',           dept: null },
  { id: 'u-cora', name: 'Cora', position: 'duty-engineer',          dept: null },
  { id: 'u-sam',  name: 'Sam',  position: 'service-manager',        dept: null },
  { id: 'u-dino', name: 'Dino', position: 'maintenance-supervisor', dept: 'maintenance' },
  { id: 'u-ed',   name: 'Ed',   position: 'plant-supervisor',       dept: 'operations' },
  { id: 'u-rey',  name: 'Rey',  position: 'technician',             dept: 'maintenance' },
  { id: 'u-joel', name: 'Joel', position: 'technician',             dept: 'maintenance' },
  { id: 'u-dan',  name: 'Dan',  position: 'technician',             dept: 'operations' },
  { id: 'u-faye', name: 'Faye', position: 'admin-assistant',        dept: null }
];
