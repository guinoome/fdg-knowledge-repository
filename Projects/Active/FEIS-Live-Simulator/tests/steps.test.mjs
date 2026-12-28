import test from 'node:test';
import assert from 'node:assert/strict';
import { K, sample, change, solve } from '../web/src/engine/model.js';
import * as W from '../web/src/engine/water.js';
import { steps, STEP_FOR } from '../web/src/engine/steps.js';

const worked = (system, changes = {}) => { const s = change(sample(system), changes), r = solve(s); return { r, list: steps(s, r) }; };
// Works out the printed line itself, so a wrong number or a wrong formula on the page fails here.
const evaluate = text => Function(`return ${text.replace(/,/g, '').replace(/×/g, '*').replace(/÷/g, '/').replace(/\u2212/g, '-').replace(/²/g, '**2').replace(/\^/g, '**').replace(/π/g, 'Math.PI').replace(/√/g, 'Math.sqrt').replace(/log10/g, 'Math.log10')}`)();

const CASES = [
  ['tank', {}], ['tank', { size: 50, npshNeeded: 2.5 }], ['tank', { pumpSpeed: 80, valve: 40 }], ['tank', { pumpSpeed: 75 }], ['tank', { valve: 0 }], ['tank', { lift: 0 }],
  ['tank', { bore: 300, h0: 13.01, q1: 0.1, h1: 13.005, q2: 0.2, h2: 0 }], // very slow water, smooth flow
  ['tank', { suctionLevel: -8, altitude: 1500, temp: 60 }], ['tap', {}], ['tap', { size: 32, tapNeeded: 0 }], ['tap', { pumpSpeed: 85 }], ['loop', {}], ['loop', { size: 50, pumpSpeed: 70, valve: 60 }],
];

test('every printed line works out to the answer printed beside it', () => {
  let lines = 0;
  for (const [system, changes] of CASES) for (const s of worked(system, changes).list) {
    if (!s.numbers) continue;
    const got = evaluate(s.numbers);
    assert.ok(Math.abs(got - s.value) <= 0.004 * Math.max(Math.abs(s.value), 0.02), `${system} ${JSON.stringify(changes)} ${s.name}: ${s.numbers} gives ${got}, page says ${s.answer} (${s.value})`);
    lines++;
  }
  assert.ok(lines > 100, `only ${lines} lines checked`);
});

// The same formula in words, with every word replaced by its value. In the pipe formulas Q is in cubic metres per second and d in metres.
function fromWords(s, r) {
  const { inputs: n, values: v, parts } = r, { a, b, c } = parts.curve, flow = r.status === 'short' ? n.demand : v.flow, pipe = ['speed', 're', 'friction', 'factor'].includes(s.id);
  const kSum = n.elbows * K.elbow + n.gates * K.gate + n.otherK + (n.valveK === undefined ? 0 : n.valveK / (n.valve / 100) ** 2);
  const losses = n.tapHeight === undefined ? NaN : W.pipe({ flow, bore: n.bore, length: n.length, roughness: n.roughness, temp: n.temp, k: kSum }).total;
  const value = {
    'maker\u2019s loss': n.equipLoss, 'maker\u2019s flow': n.equipFlow, flow, 'best flow': n.bestFlow, best: n.bestEfficiency / 100, 'air pressure': W.airPressure(n.altitude), 'gauge pressure': n.inletPressure, 'vapour pressure': W.vapourPressure(n.temp),
    'water level': n.suctionLevel, 'suction loss': v.suctionLoss, 'shaft power': v.shaft, 'motor efficiency': n.motorEfficiency / 100, efficiency: v.efficiency, power: v.power, price: n.price, 'tank size': n.tankVolume, 'head of the pump': v.head, 'pump head': v.head,
    head: v.tapHead, height: n.tapHeight, 'pipe losses': losses, 'straight pipe': v.friction, fittings: v.fittings, lift: n.lift, 'coil and chiller': v.equipment, cooling: n.cooling, 'all K added up': kSum, '\u0394T': n.deltaT, '\u03c1': W.density(n.temp), '\u03bc': W.viscosity(n.temp),
    '\u03b5': n.roughness / 1000, Re: v.re, '2g': 2 * W.G, g: W.G, f: v.factor, L: n.length, d: n.bore / 1000, v: v.waterSpeed, Q: pipe ? flow / 1000 : flow, H: v.head, s: n.pumpSpeed / 100, A: a, B: b, C: c,
  };
  const keep = ['log10', '\u03c0'], names = [...keep, ...Object.keys(value)].sort((x, y) => y.length - x.length);
  return evaluate(s.formula.replace(new RegExp(names.join('|'), 'g'), word => (keep.includes(word) ? word : `(${value[word]})`)));
}

test('every formula in words gives the same answer as its line of numbers', () => {
  const seen = new Set();
  for (const [system, changes] of CASES) { const { r, list } = worked(system, changes); for (const s of list) {
    if (!s.numbers) continue;
    const got = fromWords(s, r); seen.add(s.formula);
    assert.ok(Math.abs(got - s.value) <= 1e-6 * Math.max(Math.abs(s.value), 1), `${system} ${JSON.stringify(changes)} ${s.name}: "${s.formula}" gives ${got}, page says ${s.answer} (${s.value})`);
  } }
  assert.ok(seen.size >= 26, `only ${seen.size} different formulas checked`);
});

test('every number on the screen leads to a step, and every step names its source', () => {
  for (const [system, changes] of CASES) {
    const { r, list } = worked(system, changes), ids = list.map(s => s.id);
    assert.equal(new Set(ids).size, ids.length);
    for (const s of list) assert.ok(s.name && s.formula && s.source && s.answer, `${system}: ${JSON.stringify(s)}`);
    if (r.status !== 'ok') continue;
    for (const [shown, step] of Object.entries(STEP_FOR)) if (typeof r.values[shown] === 'number') assert.ok(ids.includes(step), `${system}: ${shown} has no step "${step}"`);
  }
});

test('the friction factor is checked a second way, and a gap above 10% would be said', () => {
  const s = worked('tank').list.find(x => x.id === 'factor');
  assert.match(s.note, /second method/i); assert.match(s.note, /[01]\.\d% apart/);
});

test('without numbers there are no steps', () => {
  assert.deepEqual(worked('tank', { lift: '' }).list, []); assert.deepEqual(worked('tank', { pumpSpeed: 0 }).list, []);
});
