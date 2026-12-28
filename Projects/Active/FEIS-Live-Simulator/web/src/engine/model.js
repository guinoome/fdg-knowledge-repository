// What the user can set, what comes out, and what may be said about it.
// The rules R1 to R10 are in FEIS-CESV-0001, section 4.
import * as W from './water.js';
import { num, plain, apart } from './text.js';

// Schedule 40 steel, inside diameters in mm: FEIS HVAC & MEP Library, tool "pipe-friction".
export const SIZES = [
  { dn: 25, bore: 26.6 }, { dn: 32, bore: 35.1 }, { dn: 40, bore: 40.9 }, { dn: 50, bore: 52.5 }, { dn: 65, bore: 62.7 },
];

// Loss values: EPANET 2.2 manual, minor loss table.
export const K = { elbow: 0.9, gate: 0.2 };

// `above` means the lowest value itself is not allowed. `optional` means the rest still works without it.
export const FIELDS = {
  pumpSpeed: { label: 'Pump speed', unit: '%', min: 0, max: 100, step: 1, help: '100% is the speed the three pump points were made for. 0 stops the pump.' },
  valve: { label: 'Valve opening', unit: '%', min: 0, max: 100, step: 5, help: '100% is fully open, 0 is shut. The loss rule K ÷ opening² is a stand-in until you have the valve maker\u2019s data.' },
  demand: { label: 'Water used at once', unit: 'L/s', min: 0, max: 100, step: 0.05, slide: 3, help: 'All taps that are open together. 0 means every tap is shut.' },
  height: { label: 'Building height', unit: 'm', min: 2, max: 200, step: 1, slide: 30, help: 'Only for the drawing. In a closed loop the water coming down lifts the water going up.' },

  lift: { label: 'Lift', unit: 'm', min: 0, max: 200, step: 0.5, slide: 25, help: 'Straight up, from the water in the lower tank to where the water comes out at the roof tank.' },
  tapHeight: { label: 'Height of the top tap', unit: 'm', min: 0, max: 200, step: 0.5, help: 'Straight up, from the water in the lower tank to the highest tap.' },
  length: { label: 'Pipe length', unit: 'm', min: 0, max: 5000, step: 1, above: true, help: 'The whole route, up and sideways, suction pipe included. For a loop: out and back.' },
  bore: { label: 'Inside diameter', unit: 'mm', min: 0, max: 1000, step: 0.1, above: true, help: 'The buttons use Schedule 40 steel. For another pipe, type the inside diameter from its maker.' },
  roughness: { label: 'Inside roughness', unit: 'mm', min: 0, max: 3, step: 0.005, help: 'Galvanized steel about 0.15, new steel about 0.045, copper and plastic about 0.0015.' },
  elbows: { label: 'Elbows', unit: '', min: 0, max: 200, step: 1, help: 'How many. Each one counts as K 0.9.' },
  gates: { label: 'Gate valves, open', unit: '', min: 0, max: 100, step: 1, help: 'How many. Each one counts as K 0.2.' },
  otherK: { label: 'Other fittings, total K', unit: '', min: 0, max: 1000, step: 0.5, help: 'Check valve 2.5, pipe entrance 0.5, pipe exit 1.0. Add strainers and meters from their makers.' },
  valveK: { label: 'Control valve K, fully open', unit: '', min: 0, max: 1000, step: 1, help: 'From the valve maker. 10 is only a sample.' },

  h0: { label: 'Head at no flow', unit: 'm', min: 0, max: 1000, step: 0.5, above: true, help: 'First point on the pump maker\u2019s curve, where the flow is 0.' },
  q1: { label: 'Middle point, flow', unit: 'L/s', min: 0, max: 5000, step: 0.1, above: true, help: 'A point near the middle of the pump maker\u2019s curve.' },
  h1: { label: 'Middle point, head', unit: 'm', min: 0, max: 1000, step: 0.5, help: 'The head at that flow.' },
  q2: { label: 'Far point, flow', unit: 'L/s', min: 0, max: 5000, step: 0.1, above: true, help: 'A point near the end of the pump maker\u2019s curve.' },
  h2: { label: 'Far point, head', unit: 'm', min: 0, max: 1000, step: 0.5, help: 'The head at that flow.' },

  bestEfficiency: { label: 'Best pump efficiency', unit: '%', min: 0, max: 100, step: 1, above: true, optional: true, help: 'The highest efficiency on the maker\u2019s sheet. Leave empty if you do not have it.' },
  bestFlow: { label: 'Flow at best efficiency', unit: 'L/s', min: 0, max: 5000, step: 0.1, above: true, optional: true, help: 'The flow where the pump works best, at full speed.' },
  motorEfficiency: { label: 'Motor efficiency', unit: '%', min: 0, max: 100, step: 1, above: true, optional: true, help: 'From the motor plate or sheet.' },
  price: { label: 'Electricity price', unit: '₱/kWh', min: 0, max: 1000, step: 0.5, optional: true, help: 'From your own electric bill.' },

  npshNeeded: { label: 'NPSH needed', unit: 'm', min: 0, max: 100, step: 0.1, optional: true, help: 'Suction head the pump needs, from the maker\u2019s sheet at your flow. Without it the suction cannot be checked.' },
  npshMargin: { label: 'Extra suction margin', unit: 'm', min: 0, max: 100, step: 0.1, optional: true, help: 'Spare suction head you want on top. Type 0 if you want none.' },
  suctionLevel: { label: 'Tank water above the pump', unit: 'm', min: -50, max: 100, step: 0.1, optional: true, help: 'Use a minus sign when the pump sits above the water.' },
  suctionLength: { label: 'Suction pipe length', unit: 'm', min: 0, max: 1000, step: 0.5, optional: true, help: 'From the lower tank to the pump. It is part of the whole pipe length.' },
  suctionK: { label: 'Suction fittings, total K', unit: '', min: 0, max: 1000, step: 0.1, optional: true, help: 'Entrance 0.5, gate valve 0.2, elbow 0.9. They are part of the fittings above.' },
  inletPressure: { label: 'Pressure at the pump inlet', unit: 'kPa', min: -100, max: 5000, step: 10, optional: true, help: 'Read from the gauge while the pump runs. The fill pressure of the loop sets it.' },

  tapNeeded: { label: 'Pressure the tap needs', unit: 'kPa', min: 0, max: 2000, step: 10, optional: true, help: 'From the fixture maker or the code you must follow. 100 is only a sample.' },
  cooling: { label: 'Cooling to carry', unit: 'kW', min: 0, max: 100000, step: 1, optional: true, help: 'From a cooling-load calculation.' },
  deltaT: { label: 'Water warms up by', unit: '°C', min: 0, max: 40, step: 0.5, above: true, optional: true, help: 'Return water temperature minus supply water temperature.' },
  equipLoss: { label: 'Coil and chiller loss', unit: 'm', min: 0, max: 200, step: 0.5, help: 'Head lost in the coil and the chiller together, from their makers.' },
  equipFlow: { label: 'Flow for that loss', unit: 'L/s', min: 0, max: 5000, step: 0.05, above: true, help: 'The flow at which the makers give that loss.' },

  maxSpeed: { label: 'Water speed limit', unit: 'm/s', min: 0, max: 10, step: 0.1, above: true, optional: true, help: 'Your own limit, or the one in your project\u2019s rules. Exactly on the limit counts as within.' },
  tankVolume: { label: 'Roof tank size', unit: 'L', min: 0, max: 10000000, step: 100, optional: true, help: 'Water the pump must bring up to fill the tank once.' },
  temp: { label: 'Water temperature', unit: '°C', min: 0, max: 95, step: 1, above: true, help: 'Warm water flows more easily but boils sooner in the pump inlet.' },
  altitude: { label: 'Height above sea level', unit: 'm', min: 0, max: 4000, step: 50, optional: true, help: 'Air pressure drops with height, and suction with it.' },
};

const PUMP = { title: 'Pump curve, from the maker\u2019s sheet', fields: ['h0', 'q1', 'h1', 'q2', 'h2'] };
const POWER = { title: 'Efficiency and cost', fields: ['bestEfficiency', 'bestFlow', 'motorEfficiency', 'price'] };
const SUCTION = { title: 'Suction', fields: ['npshNeeded', 'npshMargin', 'suctionLevel', 'suctionLength', 'suctionK'] };

export const SYSTEMS = {
  tank: {
    name: 'Roof tank', about: 'A pump fills the tank on the roof.', main: ['size', 'pumpSpeed', 'valve'],
    groups: [
      { title: 'Building and pipe', fields: ['lift', 'length', 'bore', 'roughness', 'elbows', 'gates', 'otherK', 'valveK'] },
      PUMP, SUCTION, POWER,
      { title: 'Limits, tank and water', fields: ['maxSpeed', 'tankVolume', 'temp', 'altitude'] },
    ],
    sample: {
      size: 40, pumpSpeed: 100, valve: 100, lift: 13, length: 28, bore: 40.9, roughness: 0.15, elbows: 6, gates: 2, otherK: 4, valveK: 10,
      h0: 23, q1: 2, h1: 18.5, q2: 3.5, h2: 9.5, bestEfficiency: 55, bestFlow: 2.2, motorEfficiency: 80, price: 12,
      npshNeeded: '', npshMargin: 0.6, suctionLevel: 0.2, suctionLength: 1.5, suctionK: 1.6, maxSpeed: 1.5, tankVolume: 1000, temp: 28, altitude: 0,
    },
  },
  tap: {
    name: 'Top tap', about: 'A pump keeps pressure at the highest tap.', main: ['size', 'pumpSpeed', 'demand'],
    groups: [
      { title: 'Building and pipe', fields: ['tapHeight', 'length', 'bore', 'roughness', 'elbows', 'gates', 'otherK'] },
      PUMP, SUCTION, POWER,
      { title: 'Limits and water', fields: ['tapNeeded', 'maxSpeed', 'temp', 'altitude'] },
    ],
    sample: {
      size: 25, pumpSpeed: 100, demand: 1.2, tapHeight: 11.5, length: 32, bore: 26.6, roughness: 0.15, elbows: 6, gates: 2, otherK: 3,
      h0: 32, q1: 1.5, h1: 27, q2: 3, h2: 16, bestEfficiency: 55, bestFlow: 1.6, motorEfficiency: 80, price: 12,
      npshNeeded: '', npshMargin: 0.6, suctionLevel: 0.2, suctionLength: 1.5, suctionK: 1.6, tapNeeded: 100, maxSpeed: 1.5, temp: 28, altitude: 0,
    },
  },
  loop: {
    name: 'Chilled water', about: 'A pump sends the same water round and round.', main: ['size', 'pumpSpeed', 'height'],
    groups: [
      { title: 'Pipe', fields: ['length', 'bore', 'roughness', 'elbows', 'gates', 'otherK', 'valve', 'valveK'] },
      { title: 'Cooling', fields: ['cooling', 'deltaT', 'equipLoss', 'equipFlow'] },
      PUMP, { title: 'Suction', fields: ['npshNeeded', 'npshMargin', 'inletPressure'] }, POWER,
      { title: 'Limits and water', fields: ['maxSpeed', 'temp', 'altitude'] },
    ],
    sample: {
      size: 25, pumpSpeed: 100, height: 13, length: 60, bore: 26.6, roughness: 0.045, elbows: 9, gates: 4, otherK: 4.5, valve: 100, valveK: 10,
      cooling: 31.4, deltaT: 5.56, equipLoss: 4, equipFlow: 1.35, h0: 14, q1: 1.5, h1: 11.5, q2: 2.8, h2: 6,
      bestEfficiency: 55, bestFlow: 1.6, motorEfficiency: 80, price: 12, npshNeeded: '', npshMargin: 0.6, inletPressure: 100, maxSpeed: 1.5, temp: 10, altitude: 0,
    },
  },
};

export function sample(system) {
  const { size, ...values } = SYSTEMS[system].sample;
  return { system, size, values, own: [] };
}

// Returns a new state. Everything the user sets is remembered as their own, so what is still a sample can be marked.
export function change(state, changes) {
  const next = { ...state, values: { ...state.values }, own: [...state.own] };
  for (const [key, value] of Object.entries(changes)) {
    if (key === 'size') {
      next.size = value;
      next.values.bore = SIZES.find(s => s.dn === value).bore;
      next.own = next.own.filter(k => k !== 'bore');
      continue;
    }
    next.values[key] = value;
    if (!next.own.includes(key)) next.own.push(key);
    if (key === 'bore') next.size = SIZES.find(s => s.bore === readNumber(value, 'mm').value)?.dn ?? null;
  }
  return next;
}

// The numbers that say something about the user's own building and pump, and which of them are still samples.
// Pipe size, pump speed and valve are settings that stand on the screen, so they are not counted.
export const SETTINGS = ['size', 'pumpSpeed', 'valve'];
export function samplesIn(state) {
  const { main, groups } = SYSTEMS[state.system], asked = [...main, ...groups.reduce((all, g) => all.concat(g.fields), [])].filter(id => !SETTINGS.includes(id) && !(id === 'bore' && state.size) && state.values[id] !== '');
  return { asked, left: asked.filter(id => !state.own.includes(id)) };
}

const sameUnit = (a, b) => {
  const tidy = u => u.toLowerCase().replace(/[°₱\s]/g, '').replace('php/', '/').replace('²', '2');
  return tidy(a) === tidy(b);
};

export function readNumber(input, unit = '') {
  if (typeof input === 'number') return Number.isFinite(input) ? { value: input } : { wrong: 'Type a number.' };
  const text = String(input ?? '').trim().replace(/\u2212/g, '-');
  if (text === '') return { empty: true };
  const [, digits, rest] = /^([+-]?[\d.,]*)(.*)$/s.exec(text);
  if (!/\d/.test(digits)) return { wrong: 'Type a number.' };
  if (rest.trim() && !sameUnit(rest, unit)) return { wrong: unit ? `Type a number in ${unit}.` : 'Type a number only.' };
  if (/^[+-]?(\d+|\d{1,3}(,\d{3})+)?(\.\d*)?$/.test(digits)) return { value: Number(digits.replace(/,/g, '')) };
  const point = digits.replace(',', '.');
  return { wrong: /^[+-]?\d*\.\d+$/.test(point) ? `Use a point: ${point}` : 'Type one number.' };
}

const withUnit = (value, unit) => (unit === '%' ? `${plain(value)}%` : unit ? `${plain(value)} ${unit}` : plain(value));
const lower = text => (/^[A-Z][a-z]/.test(text) ? text[0].toLowerCase() + text.slice(1) : text);

function readAll({ system, values }) {
  const n = {}, problems = [];
  const wrong = (field, message) => problems.push({ field, kind: 'wrong', message });
  for (const id of Object.keys(SYSTEMS[system].sample)) {
    if (id === 'size') continue;
    const f = FIELDS[id], read = readNumber(values[id], f.unit);
    n[id] = read.value ?? null;
    if (read.wrong) wrong(id, read.wrong);
    else if (read.empty) { if (!f.optional) problems.push({ field: id, kind: 'empty', message: 'Type a number here. 0 is allowed only if it is real.' }); }
    else if (n[id] > f.max || n[id] < f.min || (f.above && n[id] === f.min))
      wrong(id, f.above ? `Must be above ${plain(f.min)}, up to ${withUnit(f.max, f.unit)}.` : `Must be ${plain(f.min)} to ${withUnit(f.max, f.unit)}.`);
  }
  const known = (...ids) => ids.every(id => n[id] !== null && !problems.some(p => p.field === id));

  // Values that are fine alone but cannot be true together.
  const rise = { tank: 'lift', tap: 'tapHeight', loop: 'height' }[system];
  const least = system === 'loop' ? 2 : 1;
  if (known(rise, 'length') && n.length < least * n[rise])
    wrong('length', system === 'loop'
      ? `The pipe (${plain(n.length)} m) is shorter than up and down the building (${plain(2 * n[rise])} m).`
      : `The pipe (${plain(n.length)} m) is shorter than the ${lower(FIELDS[rise].label)} (${plain(n[rise])} m).`);
  if (n.suctionLength !== undefined && known('suctionLength', 'length') && n.suctionLength > n.length)
    wrong('suctionLength', 'The suction pipe is longer than the whole pipe.');
  if (known('h0', 'h1') && n.h1 >= n.h0) wrong('h1', `Head must fall as flow rises: less than ${plain(n.h0)} m here.`);
  if (known('q1', 'q2') && n.q2 <= n.q1) wrong('q2', `Must be more flow than the middle point (${plain(n.q1)} L/s).`);
  if (known('h1', 'h2') && n.h2 >= n.h1) wrong('h2', `Head must fall as flow rises: less than ${plain(n.h1)} m here.`);
  if (known('h0', 'q1', 'h1', 'q2', 'h2') && !W.fitPump([[0, n.h0], [n.q1, n.h1], [n.q2, n.h2]]))
    wrong('h1', 'These three points do not make a pump line. Read them again from the maker\u2019s curve.');
  return { n, problems };
}

const LIMIT_SLACK = 1 + 1e-9; // only for the last digit of computer arithmetic
const check = (id, name, fields) => ({ id, name, ...fields });
const missing = (id, name, note, field, more = {}) => check(id, name, { result: 'missing', note, field, ...more });

function speedCheck(n, speed) {
  if (n.maxSpeed === null) return missing('speed', 'Water speed', 'Type your water speed limit.', 'maxSpeed', { have: speed, unit: 'm/s', places: 2 });
  const over = speed > n.maxSpeed * LIMIT_SLACK, [a, b] = apart(speed, n.maxSpeed);
  return check('speed', 'Water speed', {
    result: over ? 'over' : 'within', have: speed, limit: n.maxSpeed, rule: 'most', unit: 'm/s', places: 2,
    note: over ? `Water moves at ${a} m/s. Your limit is ${b} m/s.` : `Your limit is ${plain(n.maxSpeed)} m/s.`, ...(over && { brief: `${a} m/s, your limit is ${b}.` }),
  });
}

function suctionCheck(system, n, npsh) {
  const more = { have: npsh, unit: 'm', places: 2 };
  if (npsh === null) {
    const field = (system === 'loop' ? ['inletPressure', 'altitude'] : ['suctionLevel', 'suctionLength', 'suctionK', 'altitude']).find(id => n[id] === null);
    return missing('suction', 'Suction', `Type \u201c${FIELDS[field].label}\u201d.`, field);
  }
  if (n.npshNeeded === null) return missing('suction', 'Suction', 'Type \u201cNPSH needed\u201d from the pump maker\u2019s sheet.', 'npshNeeded', more);
  if (n.npshMargin === null) return missing('suction', 'Suction', 'Type the extra margin you want, or 0.', 'npshMargin', more);
  const limit = n.npshNeeded + n.npshMargin, over = npsh * LIMIT_SLACK < limit;
  const needs = `The pump needs ${plain(n.npshNeeded)} m${n.npshMargin ? ` plus ${plain(n.npshMargin)} m margin` : ''}.`;
  return check('suction', 'Suction', {
    ...more, result: over ? 'over' : 'within', limit, rule: 'least',
    note: over ? `Only ${apart(npsh, limit)[0]} m of suction head is available. ${needs} Water could boil in the pump inlet and damage it.` : needs, ...(over && { brief: `Only ${apart(npsh, limit)[0]} m available, the pump needs ${apart(npsh, limit)[1]}. Water could boil in its inlet.` }),
  });
}

function pumpCheck(n, flow) {
  const end = n.q2 * n.pumpSpeed / 100, more = { have: flow, limit: end, rule: 'most', unit: 'L/s', places: 2 };
  return flow > end * LIMIT_SLACK
    ? missing('pump', 'Pump curve', `The flow is past the last pump point you typed (${num(end)} L/s at this speed). Type a point further out.`, 'q2', more)
    : check('pump', 'Pump curve', { ...more, result: 'within', note: `Your pump points reach ${num(end)} L/s at this speed.` });
}

function pressureCheck(n, pressure) {
  const more = { have: pressure, unit: 'kPa', places: 1 };
  if (n.tapNeeded === null) return missing('pressure', 'Tap pressure', 'Type the pressure the tap needs.', 'tapNeeded', more);
  const over = pressure * LIMIT_SLACK < n.tapNeeded, [a, b] = apart(pressure, n.tapNeeded, 1);
  return check('pressure', 'Tap pressure', {
    ...more, result: over ? 'over' : 'within', limit: n.tapNeeded, rule: 'least',
    note: over ? `The top tap gets ${a} kPa. It needs ${b} kPa.` : `The tap needs ${plain(n.tapNeeded)} kPa.`, ...(over && { brief: `The top tap gets ${a} kPa, it needs ${b}.` }),
  });
}

function coolingCheck(n, flow, needed) {
  const more = { have: flow, unit: 'L/s', places: 2 };
  if (needed === null) {
    const field = n.cooling === null ? 'cooling' : 'deltaT';
    return missing('cooling', 'Cooling flow', `Type \u201c${FIELDS[field].label}\u201d.`, field, more);
  }
  const over = flow * LIMIT_SLACK < needed, [a, b] = apart(flow, needed);
  return check('cooling', 'Cooling flow', {
    ...more, result: over ? 'over' : 'within', limit: needed, rule: 'least',
    note: over ? `The loop moves ${a} L/s. The cooling needs ${b} L/s.` : `The cooling needs ${b} L/s.`, ...(over && { brief: `The loop moves ${a} L/s, the cooling needs ${b}.` }),
  });
}

const CHECKS = {
  tank: [['speed', 'Water speed'], ['suction', 'Suction'], ['pump', 'Pump curve']],
  tap: [['pressure', 'Tap pressure'], ['speed', 'Water speed'], ['suction', 'Suction'], ['pump', 'Pump curve']],
  loop: [['cooling', 'Cooling flow'], ['speed', 'Water speed'], ['suction', 'Suction'], ['pump', 'Pump curve']],
};
const SIZE_DECIDES = ['speed', 'pressure', 'cooling'];

// Everything except the verdict, because auto-size and the suggestions need it too.
function evaluate(state) {
  const { system } = state, { n, problems } = readAll(state);
  if (problems.length) return { status: problems.some(p => p.kind === 'wrong') ? 'wrong' : 'ask', problems, checks: [], notes: [] };

  const speed = n.pumpSpeed / 100, curve = W.fitPump([[0, n.h0], [n.q1, n.h1], [n.q2, n.h2]]);
  const valveOpen = n.valve === undefined ? 1 : n.valve / 100, valveK = n.valveK === undefined ? 0 : n.valveK / valveOpen ** 2;
  const fittingsK = n.elbows * K.elbow + n.gates * K.gate + n.otherK;
  const route = { bore: n.bore, length: n.length, roughness: n.roughness, temp: n.temp, k: fittingsK + valveK };
  const losses = flow => W.pipe({ ...route, flow });
  const equipment = flow => (system === 'loop' ? n.equipLoss * (flow / n.equipFlow) ** 2 : 0);
  const still = { tank: n.lift, tap: n.tapHeight, loop: 0 }[system];
  const wanted = system === 'tap' && n.tapNeeded !== null ? W.toHead(n.tapNeeded, n.temp) : 0;
  const pumpEnds = speed * (curve.a / curve.b) ** (1 / curve.c);
  const base = {
    inputs: n, problems, notes: [],
    lines: {
      pump: flow => W.pumpHead(curve, flow, speed),
      pipe: valveOpen === 0 ? null : flow => still + wanted + losses(flow).total + equipment(flow),
      pumpEnds: speed ? pumpEnds : 0, typedEnd: n.q2 * speed, still: still + wanted,
    },
    parts: { curve, fittingsK, valveK, wanted, still },
  };
  const noFlow = (status, values, note) => ({
    ...base, status, values: { flow: 0, waterSpeed: 0, power: null, ...values },
    checks: CHECKS[system].map(([id, name]) => missing(id, name, note)),
  });
  if (speed === 0) return noFlow('off', { head: 0 }, 'The pump is off.');
  if (valveOpen === 0) return noFlow('shut', { head: speed ** 2 * curve.a }, 'The valve is shut, so no water moves.');

  let flow, head;
  if (system === 'tap') {
    flow = n.demand;
    if (flow > pumpEnds) return noFlow('short', { head: 0, beyond: true, pumpEnds }, 'The pump cannot move this much water.');
    head = base.lines.pump(flow);
    const left = head - still - losses(flow).total;
    if (left < 0) return noFlow('short', { head, short: -left }, 'Water does not reach the top tap.');
  } else {
    const point = W.workingPoint(curve, speed, base.lines.pipe);
    if (point.flow === undefined)
      return noFlow('short', { head: speed ** 2 * curve.a, short: point.short, lowestSpeed: 100 * Math.sqrt(still / curve.a) }, 'The pump gives no flow.');
    ({ flow, head } = point);
  }

  const p = losses(flow), rho = W.density(n.temp);
  const efficiency = n.bestFlow === null || n.bestEfficiency === null ? null
    : W.pumpEfficiency({ flow: n.bestFlow, efficiency: n.bestEfficiency / 100 }, flow, speed) || null;
  const shaft = efficiency && flow > 0 ? W.shaftPower({ flow, head, efficiency, density: rho }) : null;
  const power = shaft === null || n.motorEfficiency === null ? null : shaft / (n.motorEfficiency / 100);
  const costPerHour = power === null || n.price === null ? null : power * n.price;

  let npsh = null, suctionLoss = null;
  if (system === 'loop') {
    if (n.inletPressure !== null && n.altitude !== null)
      npsh = W.toHead(W.airPressure(n.altitude) + n.inletPressure - W.vapourPressure(n.temp), n.temp);
  } else if ([n.suctionLevel, n.suctionLength, n.suctionK, n.altitude].every(x => x !== null)) {
    suctionLoss = W.pipe({ ...route, flow, length: n.suctionLength, k: n.suctionK }).total;
    npsh = W.suctionHead({ altitude: n.altitude, temp: n.temp, level: n.suctionLevel, loss: suctionLoss });
  }

  const values = {
    flow, head, waterSpeed: p.speed, re: p.re, factor: p.factor, regime: p.regime, friction: p.friction, fittings: p.fittings,
    efficiency, shaft, power, costPerHour, costPerM3: costPerHour === null ? null : costPerHour / (flow * 3.6), npsh, suctionLoss,
  };
  const checks = [speedCheck(n, p.speed), suctionCheck(system, n, npsh), pumpCheck(n, flow)];
  if (system === 'tank') values.fillMinutes = n.tankVolume === null ? null : n.tankVolume / flow / 60;
  if (system === 'tap') {
    values.tapHead = head - still - p.total;
    values.tapPressure = W.toKpa(values.tapHead, n.temp);
    values.pressureSpare = n.tapNeeded === null ? null : values.tapPressure - n.tapNeeded;
    checks.unshift(pressureCheck(n, values.tapPressure));
  }
  if (system === 'loop') {
    const carried = rho / 1000 * 4.186; // kW per L/s and °C, FEIS-F-MEC-011
    values.equipment = equipment(flow);
    values.coolingCarried = n.deltaT === null ? null : flow * carried * n.deltaT;
    values.flowNeeded = n.cooling === null || n.deltaT === null ? null : n.cooling / (carried * n.deltaT);
    checks.unshift(coolingCheck(n, flow, values.flowNeeded));
  }

  const { notes } = base;
  if (p.regime === 'uncertain') notes.push('The flow is between smooth and turbulent, so the pipe loss is uncertain.');
  if (p.speed > 0 && p.speed < 0.6) notes.push('Slow water: under about 0.6 m/s, dirt and air may settle in the pipe.');
  if (p.speed > 2.5) notes.push('Fast water: over about 2.5 m/s, check for noise, wear and water hammer.');
  if (n.bestFlow !== null && n.bestEfficiency !== null && efficiency === null && flow > 0)
    notes.push('Power is not calculated: the flow is too far from the pump\u2019s best point.');
  return { ...base, status: 'ok', values, checks };
}

const sizeRange = `DN${SIZES[0].dn} to DN${SIZES[SIZES.length - 1].dn}`;

export function autoSize(state) {
  let last;
  for (const { dn } of SIZES) {
    last = evaluate(change(state, { size: dn }));
    if (last.problems.length) return { size: null, title: 'Fill in the missing values first.' };
    const deciding = last.checks.filter(c => SIZE_DECIDES.includes(c.id));
    const unknown = last.status === 'ok' && deciding.find(c => c.result === 'missing');
    if (unknown) return { size: null, title: unknown.note, field: unknown.field };
    if (last.status === 'ok' && deciding.every(c => c.result === 'within')) return { size: dn };
  }
  if (last.status !== 'ok') return { size: null, title: 'No pipe size helps: the pump gives no flow.' };
  const failing = last.checks.filter(c => SIZE_DECIDES.includes(c.id) && c.result === 'over');
  return {
    size: null, title: `None of ${sizeRange} fits.`,
    detail: `DN${SIZES[SIZES.length - 1].dn} gives ${failing.map(c => `${apart(c.have, c.limit, c.places)[0]} ${c.unit}`).join(' and ')}.`,
  };
}

// The lowest whole-percent speed, up to 100%, for which `good` is true.
function lowestSpeed(state, good) {
  for (let speed = 1; speed <= 100; speed++) if (good(evaluate(change(state, { pumpSpeed: speed })))) return speed;
  return null;
}

const listOf = checks => checks.map(c => lower(c.name)).join(', ');
const missingTitle = checks => `${checks.length} ${checks.length === 1 ? 'check' : 'checks'} missing: ${listOf(checks)}`;
const trySize = dn => ({ label: `Try DN${dn}`, set: { size: dn } });
const trySpeed = speed => ({ label: `Try ${speed}% speed`, set: { pumpSpeed: speed } });

function problemVerdict(problems) {
  const first = problems.find(p => p.kind === 'wrong') ?? problems[0], label = lower(FIELDS[first.field].label);
  const more = problems.length > 1 ? ` ${problems.length - 1} more to fix.` : '';
  return first.kind === 'wrong'
    ? { kind: 'wrong', title: `Check the ${label}`, detail: first.message + more, action: { label: 'Fix it', field: first.field } }
    : { kind: 'ask', title: `Type the ${label} to see a result`, detail: `Nothing is guessed for you.${more}`, action: { label: 'Type it', field: first.field } };
}

function shortVerdict(state, r) {
  const { system } = state, { values: v, inputs: n } = r;
  if (v.beyond) return { kind: 'over', title: `The pump cannot move ${plain(n.demand)} L/s`, detail: `At this speed it ends at ${num(v.pumpEnds)} L/s, with no pressure left.` };
  const metres = apart(v.short, 0)[0];
  if (system === 'tap') {
    const fit = autoSize(state), better = fit.size ? null : lowestSpeed(state, x => x.status === 'ok' && x.checks[0].result !== 'over') ?? lowestSpeed(state, x => x.status === 'ok');
    return {
      kind: 'over', title: `No water at the top tap: ${metres} m short`,
      detail: `Height and pipe losses use up the pump\u2019s ${num(v.head)} m.`,
      action: fit.size ? trySize(fit.size) : better ? trySpeed(better) : undefined,
    };
  }
  const enough = lowestSpeed(state, x => x.status === 'ok');
  return {
    kind: 'over', title: `No flow: the pump is ${metres} m short`,
    detail: `It reaches ${num(v.head)} m at ${plain(n.pumpSpeed)}% speed. The lift is ${plain(r.parts.still)} m. ` +
      (enough ? `The lowest speed that lifts is ${num(v.lowestSpeed, 1)}%.` : 'It needs a stronger pump or less lift.'),
    action: enough ? trySpeed(enough) : undefined,
  };
}

function okVerdict(state, r) {
  const over = r.checks.filter(c => c.result === 'over'), open = r.checks.filter(c => c.result === 'missing');
  if (!over.length && !open.length)
    return { kind: 'within', title: 'Within your limits', detail: 'For study and first sizing. A licensed engineer or master plumber decides.' };
  if (!over.length) return { kind: 'missing', title: missingTitle(open), detail: open[0].note, action: { label: 'Type it', field: open[0].field } };

  const detail = [over[0].brief];
  let action;
  if (over.some(c => SIZE_DECIDES.includes(c.id))) {
    const fit = autoSize(state);
    if (fit.size) action = trySize(fit.size);
    else {
      const speed = lowestSpeed(state, x => x.status === 'ok' && x.checks.every(c => !SIZE_DECIDES.includes(c.id) || c.result === 'within'));
      if (speed && over.some(c => c.rule === 'least')) action = trySpeed(speed);
      else detail.push([fit.title, fit.detail].filter(Boolean).join(' '));
    }
  }
  if (open.length) detail.push(`Not checked: ${listOf(open)}.`);
  return { kind: 'over', title: `Over limit: ${listOf(over)}`, detail: detail.join(' '), action };
}

export function solve(state) {
  const r = evaluate(state);
  const verdict = r.problems.length ? problemVerdict(r.problems)
    : r.status === 'off' ? { kind: 'still', title: 'Pump is off', detail: 'No water moves. Raise the pump speed to start it.' }
    : r.status === 'shut' ? { kind: 'still', title: 'Valve shut', detail: `No water moves. The pump pushes against the valve with ${num(r.values.head)} m of head. Running long like this heats a pump.` }
    : r.status === 'short' ? shortVerdict(state, r)
    : okVerdict(state, r);
  if (!verdict.action) delete verdict.action;
  return { ...r, verdict };
}
