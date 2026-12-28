import test from 'node:test';
import assert from 'node:assert/strict';
import { SYSTEMS, FIELDS, SIZES, sample, change, solve, autoSize, readNumber } from '../web/src/engine/model.js';

const at = (system, changes = {}) => solve(change(sample(system), changes));
const tank = changes => at('tank', changes);
const near = (got, want, what, tolerance = 0.005) =>
  assert.ok(Math.abs(got - want) <= tolerance * Math.abs(want), `${what}: got ${got}, expected ${want}`);
const result = (r, id) => r.checks.find(c => c.id === id);

test('the five inside diameters are Schedule 40 steel: outside diameter less two walls', () => {
  const steel = { 25: [33.4, 3.38], 32: [42.2, 3.56], 40: [48.3, 3.68], 50: [60.3, 3.91], 65: [73, 5.16] };
  assert.deepEqual(SIZES.map(s => s.dn), Object.keys(steel).map(Number));
  for (const { dn, bore } of SIZES) assert.equal(bore, Number((steel[dn][0] - 2 * steel[dn][1]).toFixed(1)), `DN${dn}`);
  for (const id of Object.keys(SYSTEMS)) { const s = sample(id); assert.equal(s.values.bore, SIZES.find(x => x.dn === s.size).bore, id); }
});

test('W1: DN40 with everything open is over the water speed limit', () => {
  const r = tank();
  assert.equal(r.status, 'ok');
  near(r.values.flow, 2.086, 'flow'); near(r.values.head, 18.11, 'head'); near(r.values.waterSpeed, 1.59, 'speed');
  near(r.values.power, 0.841, 'power'); near(r.values.costPerM3, 1.34, 'cost'); near(r.values.fillMinutes, 8.0, 'fill time');
  assert.equal(r.verdict.kind, 'over'); assert.equal(r.verdict.title, 'Over limit: water speed');
  assert.deepEqual(r.verdict.action, { label: 'Try DN50', set: { size: 50 } });
  assert.equal(r.verdict.detail, '1.59 m/s, your limit is 1.50. Not checked: suction.');
});

test('W2: DN50 has one check missing, and is not called good', () => {
  const r = tank({ size: 50 });
  near(r.values.flow, 2.591, 'flow'); near(r.values.head, 15.52, 'head'); near(r.values.waterSpeed, 1.20, 'speed');
  near(r.values.power, 0.922, 'power'); near(r.values.costPerM3, 1.19, 'cost'); near(r.values.fillMinutes, 6.4, 'fill time', 0.01);
  assert.equal(r.verdict.kind, 'missing'); assert.equal(r.verdict.title, '1 check missing: suction');
  assert.deepEqual(r.verdict.action, { label: 'Type it', field: 'npshNeeded' });
  assert.equal(result(r, 'suction').result, 'missing');
});

test('W3: pump speed 80%', () => {
  const r = tank({ pumpSpeed: 80 });
  near(r.values.flow, 0.853, 'flow'); near(r.values.head, 13.88, 'head');
});

test('W4: at 75% speed the pump is 0.06 m short, and 75.2% is the lowest speed that lifts', () => {
  const r = tank({ pumpSpeed: 75 });
  assert.equal(r.status, 'short'); assert.equal(r.values.flow, 0);
  near(r.values.short, 0.0625, 'metres missing'); near(r.values.lowestSpeed, 75.2, 'lowest speed', 0.0005);
  assert.equal(r.verdict.title, 'No flow: the pump is 0.06 m short');
  assert.deepEqual(r.verdict.action, { label: 'Try 76% speed', set: { pumpSpeed: 76 } });
  assert.equal(tank({ pumpSpeed: 76 }).status, 'ok');
  assert.equal(r.checks.some(c => c.result === 'within'), false);
});

test('a pump that is too weak even at full speed says so and offers no speed', () => {
  const r = tank({ lift: 25 });
  assert.equal(r.status, 'short'); near(r.values.short, 2, 'metres missing');
  assert.equal(r.verdict.action, undefined); assert.match(r.verdict.detail, /stronger pump/);
});

test('W5: valve 25% open', () => {
  const r = tank({ valve: 25 });
  near(r.values.flow, 1.215, 'flow'); near(r.values.head, 21.31, 'head');
});

test('W6: a shut valve is not a weak pump', () => {
  const r = tank({ valve: 0 });
  assert.equal(r.status, 'shut'); assert.equal(r.values.flow, 0); assert.equal(r.verdict.title, 'Valve shut');
  assert.doesNotMatch(JSON.stringify(r.verdict), /short|small|stronger/);
});

test('a stopped pump is its own state, whatever the valve does', () => {
  assert.equal(tank({ pumpSpeed: 0 }).verdict.title, 'Pump is off');
  assert.equal(tank({ pumpSpeed: 0, valve: 0 }).status, 'off');
});

test('W7: with the maker\'s NPSH typed in, everything is checked', () => {
  const r = tank({ size: 50, npshNeeded: '2.5' });
  near(r.values.npsh, 10.01, 'NPSH available');
  assert.equal(r.verdict.kind, 'within'); assert.equal(r.verdict.title, 'Within your limits');
});

test('W8: both faults are named', () => {
  const r = tank({ suctionLevel: -8, npshNeeded: 2.5 });
  near(r.values.npsh, 1.64, 'NPSH available');
  assert.equal(r.verdict.title, 'Over limit: water speed, suction');
});

test('W9 and W10: auto-size takes the smallest size that fits, or says that none does', () => {
  assert.deepEqual(autoSize(sample('tank')), { size: 50 });
  const none = autoSize(change(sample('tank'), { maxSpeed: 0.8 }));
  assert.equal(none.size, null); assert.equal(none.title, 'None of DN25 to DN65 fits.');
  assert.match(none.detail, /DN65 gives 0\.90 m\/s/);
  const r = tank({ maxSpeed: 0.8 });
  assert.match(r.verdict.detail, /None of DN25 to DN65 fits/); assert.equal(r.verdict.action, undefined);
});

test('W11: an empty lift asks and shows no result', () => {
  const r = tank({ lift: '' });
  assert.equal(r.status, 'ask'); assert.equal(r.verdict.title, 'Type the lift to see a result');
  assert.deepEqual(r.verdict.action, { label: 'Type it', field: 'lift' });
  assert.equal(r.values, undefined); assert.deepEqual(r.checks, []);
});

test('W12: a lift of 0 is a real value', () => {
  const r = tank({ lift: '0' });
  near(r.values.flow, 3.183, 'flow'); near(r.values.head, 11.80, 'head');
});

test('W13: in a closed loop the building height does not change the pump head', () => {
  const low = at('loop', { height: 6 }), high = at('loop', { height: 30 });
  assert.equal(low.status, 'ok'); assert.equal(low.values.head, high.values.head); assert.equal(low.values.flow, high.values.flow);
});

test('booster to the top tap: pressure left, in the same answers as the separate program', () => {
  const small = at('tap'), larger = at('tap', { size: 32 });
  near(small.values.tapPressure, 54.7, 'DN25 pressure'); near(small.values.waterSpeed, 2.159, 'DN25 speed');
  assert.equal(small.verdict.title, 'Over limit: tap pressure, water speed');
  assert.deepEqual(small.verdict.action, { label: 'Try DN32', set: { size: 32 } });
  near(larger.values.tapPressure, 138.4, 'DN32 pressure'); near(larger.values.tapHead, 14.163, 'DN32 head left');
  near(larger.values.pressureSpare, 38.4, 'spare', 0.01);
});

test('TRAP-03: water that does not reach the tap is a fail that says how much is missing', () => {
  const r = at('tap', { pumpSpeed: 85 });
  assert.equal(r.status, 'short'); near(r.values.short, 3.101, 'metres missing');
  assert.equal(r.verdict.title, 'No water at the top tap: 3.10 m short');
});

test('more water than the pump can ever move is said in those words', () => {
  assert.equal(at('tap', { demand: 9 }).verdict.title, 'The pump cannot move 9 L/s');
});

test('no taps open is allowed: pressure is shown, power is not', () => {
  const r = at('tap', { demand: 0 });
  assert.equal(r.status, 'ok'); near(r.values.tapHead, 32 - 11.5, 'head left'); assert.equal(r.values.waterSpeed, 0); assert.equal(r.values.power, null);
});

test('closed loop: flow against what the cooling needs', () => {
  const small = at('loop'), larger = at('loop', { size: 32 });
  near(small.values.flow, 0.8985, 'DN25 flow'); near(small.values.flowNeeded, 1.3495, 'flow needed');
  assert.equal(small.verdict.title, 'Over limit: cooling flow, water speed'); assert.equal(small.verdict.action.label, 'Try DN32');
  near(larger.values.flow, 1.4176, 'DN32 flow'); near(larger.values.head, 11.75, 'DN32 head');
  assert.equal(larger.verdict.title, '1 check missing: suction');
});

test('TRAP-01: pressure and head never share a number', () => {
  const r = at('tap', { size: 32 });
  near(r.values.tapPressure / r.values.tapHead, 9.77, 'kPa per metre at 28 °C');
});

test('R5 and review focus: wrong values are refused with the reason', () => {
  const refused = (changes, field, words) => {
    const r = tank(changes);
    assert.equal(r.status, 'wrong', JSON.stringify(changes)); assert.equal(r.values, undefined);
    assert.equal(r.problems[0].field, field); assert.match(r.problems[0].message, words); assert.equal(r.verdict.kind, 'wrong');
  };
  refused({ lift: -1 }, 'lift', /0 to/); refused({ lift: 'abc' }, 'lift', /[Nn]umber/); refused({ lift: NaN }, 'lift', /[Nn]umber/);
  refused({ lift: Infinity }, 'lift', /[Nn]umber/); refused({ motorEfficiency: 0 }, 'motorEfficiency', /above 0/);
  refused({ motorEfficiency: 101 }, 'motorEfficiency', /100/); refused({ bestEfficiency: 0 }, 'bestEfficiency', /above 0/);
  refused({ lift: 30 }, 'length', /shorter than the lift/);
  refused({ h1: 25 }, 'h1', /fall/); refused({ q2: 1 }, 'q2', /more flow/);
  refused({ suctionLength: 40 }, 'suctionLength', /longer than the whole pipe/);
});

test('numbers as people type them', () => {
  assert.deepEqual(readNumber('1,000', 'L'), { value: 1000 }); assert.deepEqual(readNumber('13 m', 'm'), { value: 13 });
  assert.deepEqual(readNumber(' 80% ', '%'), { value: 80 }); assert.deepEqual(readNumber('.5', 'm'), { value: 0.5 });
  assert.deepEqual(readNumber('\u22128', 'm'), { value: -8 }); assert.deepEqual(readNumber('12,345.5', 'L'), { value: 12345.5 });
  assert.deepEqual(readNumber('0', 'm'), { value: 0 }); assert.deepEqual(readNumber('', 'm'), { empty: true }); assert.deepEqual(readNumber('  ', 'm'), { empty: true });
  assert.match(readNumber('13,5', 'm').wrong, /13\.5/); assert.match(readNumber('13 ft', 'm').wrong, /in m\b/); assert.match(readNumber('13 mm', 'm').wrong, /in m\b/);
  for (const bad of ['1e3', '--5', '1.2.3', '1,00,000', 'five', '.', '-', ',']) assert.ok(readNumber(bad, 'm').wrong, bad);
});

test('exactly on the limit counts as within, a hair over does not', () => {
  const speed = tank({ size: 50 }).values.waterSpeed;
  assert.equal(result(tank({ size: 50, maxSpeed: speed }), 'speed').result, 'within');
  assert.equal(result(tank({ size: 50, maxSpeed: speed * 0.9999 }), 'speed').result, 'over');
});

test('an empty limit, efficiency or price is missing, never zero and never a guess', () => {
  assert.equal(result(tank({ maxSpeed: '' }), 'speed').result, 'missing');
  assert.equal(tank({ maxSpeed: '' }).verdict.title, '2 checks missing: water speed, suction');
  const r = tank({ bestEfficiency: '' });
  assert.equal(r.values.power, null); assert.equal(r.values.costPerM3, null); near(r.values.flow, 2.086, 'flow still works');
  assert.equal(tank({ price: '' }).values.costPerM3, null); assert.equal(tank({ price: 0 }).values.costPerM3, 0);
});

test('a working point past the last pump point typed is not checked', () => {
  const r = tank({ size: 65, lift: 0, npshNeeded: 2.5 });
  assert.ok(r.values.flow > 3.5); assert.equal(result(r, 'pump').result, 'missing'); assert.equal(r.verdict.title, '1 check missing: pump curve');
  assert.equal(result(tank(), 'pump').result, 'within');
});

test('slow, fast and uncertain water get a warning, whatever limit was typed', () => {
  const water = changes => { const r = solve(change(sample('tank'), changes)); return [r.checks.find(c => c.id === 'speed').result, r.notes]; };
  assert.deepEqual(water({ size: 50 }), ['within', []]);
  assert.deepEqual(water({ valve: 10 }), ['within', ['Slow water: under about 0.6 m/s, dirt and air may settle in the pipe.']]);
  assert.deepEqual(water({ size: 32, lift: 0, length: 10, elbows: 0, maxSpeed: 4 }), ['within', ['Fast water: over about 2.5 m/s, check for noise, wear and water hammer.']]);
  assert.match(water({ valve: 1.5 })[1].join(' '), /between smooth and turbulent/);
  for (const changes of [{ valve: 0 }, { pumpSpeed: 0 }, { pumpSpeed: 75 }, { lift: null }, { lift: -1 }]) assert.deepEqual(solve(change(sample('tank'), changes)).notes, [], JSON.stringify(changes));
});

test('same inputs, same results; and solving changes nothing it was given', () => {
  const state = sample('tank'), before = JSON.stringify(state);
  assert.equal(JSON.stringify(solve(state)), JSON.stringify(solve(state))); assert.equal(JSON.stringify(state), before);
});

test('sample values stay marked until the user types their own', () => {
  const state = change(sample('tank'), { lift: 13 });
  assert.deepEqual(sample('tank').own, []); assert.deepEqual(state.own, ['lift']);
  assert.equal(change(state, { size: 50 }).values.bore, 52.5);
  assert.equal(change(state, { bore: 48 }).size, null);
});

test('every system shows three controls, and every field it uses is described once', () => {
  for (const [id, system] of Object.entries(SYSTEMS)) {
    assert.equal(system.main.length, 3, id);
    const listed = [...system.main.filter(f => f !== 'size'), ...system.groups.flatMap(g => g.fields)];
    assert.equal(new Set(listed).size, listed.length, `${id}: a field is listed twice`);
    assert.deepEqual([...listed].sort(), Object.keys(system.sample).filter(k => k !== 'size').sort(), id);
    for (const f of listed) assert.ok(FIELDS[f].label && FIELDS[f].help, f);
  }
  assert.deepEqual(SIZES.map(s => s.dn), [25, 32, 40, 50, 65]);
});

test('no result ever uses the words the rules forbid', () => {
  const words = JSON.stringify([tank(), tank({ size: 50 }), tank({ size: 50, npshNeeded: 2 }), at('tap'), at('loop'), SYSTEMS, FIELDS]);
  assert.doesNotMatch(words, /\bsafe\b|approved|guarantee/i);
});
