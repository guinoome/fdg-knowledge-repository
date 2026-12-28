import test from 'node:test';
import assert from 'node:assert/strict';
import { sample, change, solve } from '../web/src/engine/model.js';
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
