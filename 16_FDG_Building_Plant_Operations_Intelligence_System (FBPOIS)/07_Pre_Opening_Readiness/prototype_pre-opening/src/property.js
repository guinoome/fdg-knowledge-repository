// Sample Hotel settings. Per BUILDING.md + 02 section 6.
// All dates stored as "days from today" so the sample never goes stale.
// Clock anchor for the pack: 23 December 2026 (per 02 section 6).

// Sample Hotel building model, per Francis's 2026-12-24 update:
//   floors 5-18 have 25 rooms each
//   floor 19 has 7 rooms (penthouse)
//   roof deck carries the high-zone plant: potable booster pump, chilled
//     water make-up pump, overhead tank, HZ heat pumps. A "+" affordance
//     on the roof deck lets the user add more plant items later.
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

// Pre-opening punchlist template: the standard checkpoints an inspector
// walks through in each guest room before the room can be released.
// Each item names a system so a Fail creates a snag routed to the right
// department (sys-light → Maintenance, sys-ac → Maintenance, etc.) using
// the existing SYSTEMS table. The "+" button on the punchlist form lets
// the inspector add a one-off checkpoint for this room without editing
// the template.
window.PUNCHLIST_TEMPLATE = [
  { category: 'Door and entry', items: [
    { key: 'door-close',    label: 'Door closes and latches',       system: 'sys-door' },
    { key: 'door-lock',     label: 'Lock and card reader work',     system: 'sys-door' },
    { key: 'door-number',   label: 'Room number plate installed',   system: 'sys-finish' },
    { key: 'door-peephole', label: 'Peephole clear',                system: 'sys-door' }
  ]},
  { category: 'Lights and power', items: [
    { key: 'lights-all',    label: 'All lights work',               system: 'sys-light' },
    { key: 'switches',      label: 'All switches work',             system: 'sys-light' },
    { key: 'sockets',       label: 'All sockets work and plated',   system: 'sys-light' },
    { key: 'bedside-lamp',  label: 'Bedside lamps work',            system: 'sys-light' }
  ]},
  { category: 'AC and cooling', items: [
    { key: 'ac-cold',       label: 'AC blows cold on set',          system: 'sys-ac' },
    { key: 'ac-controls',   label: 'AC controls respond',           system: 'sys-ac' },
    { key: 'ac-quiet',      label: 'AC not noisy',                  system: 'sys-ac' },
    { key: 'ac-no-leak',    label: 'AC not leaking',                system: 'sys-ac' }
  ]},
  { category: 'Plumbing', items: [
    { key: 'hot-cold',      label: 'Hot and cold taps OK',          system: 'sys-plumbing' },
    { key: 'shower',        label: 'Shower flow and drain OK',      system: 'sys-plumbing' },
    { key: 'toilet-flush',  label: 'Toilet flushes cleanly',        system: 'sys-plumbing' },
    { key: 'no-leak',       label: 'No visible leaks',              system: 'sys-plumbing' }
  ]},
  { category: 'Finishes', items: [
    { key: 'paint',         label: 'Paint even, no touch-ups',      system: 'sys-finish' },
    { key: 'floor-clean',   label: 'Floor clean, no bubbles',       system: 'sys-finish' },
    { key: 'mirrors',       label: 'Mirrors clean, no chips',       system: 'sys-finish' }
  ]},
  { category: 'Fire and safety', items: [
    { key: 'smoke-detector',label: 'Smoke detector tested',         system: 'sys-fire' },
    { key: 'sprinkler',     label: 'Sprinkler head clear',          system: 'sys-fire' },
    { key: 'fire-exit-sign',label: 'Fire exit map on door',         system: 'sys-fire' }
  ]}
];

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
