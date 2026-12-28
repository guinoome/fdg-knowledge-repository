import test from 'node:test';
import assert from 'node:assert/strict';
import { sample, change, solve } from '../web/src/engine/model.js';
import { words } from '../web/src/ui/words.js';
import { randomStates } from './random_cases.mjs';

const say = (system, changes = {}) => { const s = change(sample(system), changes); return words(s, solve(s)); };
const flat = w => [...w.callouts.map(c => `${c.title}|${c.text}|${c.result ?? ''}`), ...w.tiles.map(t => `${t.value} ${t.unit}|${t.label}`)];

test('the words of the approved picture, before and after DN50', () => {
  assert.deepEqual(flat(say('tank')), ['Roof tank|1,000 L in 8.0 min|', '1.59 m/s|over your limit|over', 'Pump|18.1 m of head|', '2.09 L/s|water flow', '0.84 kW|power used', '₱1.34 |per m³, at ₱12/kWh']);
  assert.deepEqual(flat(say('tank', { size: 50 })), ['Roof tank|1,000 L in 6.4 min|', '1.20 m/s|within your limit|within', 'Pump|15.5 m of head|', '2.59 L/s|water flow', '0.92 kW|power used', '₱1.19 |per m³, at ₱12/kWh']);
});

test('pressure at the tap and cooling in the loop lead in their own systems', () => {
  assert.deepEqual(flat(say('tap', { size: 32 })).slice(0, 2), ['138.4 kPa|tap needs 100|within', '1.24 m/s|within your limit|within']);
  assert.equal(say('loop', { size: 32 }).callouts[0].result, 'within'); assert.match(say('loop').callouts[0].text, /needs 31\.4 kW/);
});

test('standing water, missing values and broken input never show a made-up number', () => {
  assert.deepEqual(flat(say('tank', { pumpSpeed: 0 })), ['Roof tank|no water arrives|', '0 m/s|water stands still|', 'Pump|is off|', '0 L/s|water flow', '0 kW|power used', '– |per m³, at ₱12/kWh']);
  assert.equal(say('tank', { valve: 0 }).callouts[2].text, '23.0 m, valve shut');
  const none = say('tank', { bestFlow: '', price: '' }); assert.equal(none.tiles[1].value, '–'); assert.equal(none.tiles[2].label, 'per m³, not calculated');
  const asked = say('tank', { lift: '' }); assert.ok(asked.callouts.every(c => c.text === '–' || c.title === '–')); assert.ok(asked.tiles.every(t => t.value === '–'));
  assert.equal(say('tank', { maxSpeed: '' }).callouts[1].text, 'no limit typed');
});

test('two different numbers never look the same: 1.504 over a limit of 1.5', () => {
  let state = sample('tank'); state = change(state, { maxSpeed: solve(state).values.waterSpeed - 0.0004 });
  const c = words(state, solve(state)).callouts[1]; assert.equal(c.result, 'over'); assert.notEqual(c.title, `${solve(state).inputs.maxSpeed.toFixed(2)} m/s`);
});

test('600 random systems: no broken words', () => {
  for (const state of randomStates(600, 5)) { const w = words(state, solve(state)); assert.ok(!/NaN|undefined|null|Infinity/.test(JSON.stringify([w.callouts.map(c => [c.title, c.text]), w.tiles.map(t => [t.value, t.unit, t.label]), w.rise, w.scene])), JSON.stringify(w)); }
});
