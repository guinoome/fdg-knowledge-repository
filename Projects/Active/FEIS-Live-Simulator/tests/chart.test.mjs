import test from 'node:test';
import assert from 'node:assert/strict';
import { sample, change, solve } from '../web/src/engine/model.js';
import { chart, ticks } from '../web/src/ui/chart.js';
import { randomStates } from './random_cases.mjs';

const box = { width: 340, height: 200, em: 1 };
const draw = (state, before) => chart({ state, result: solve(state), before: before && { state: before, result: solve(before) }, ...box });
const paths = svg => [...svg.matchAll(/data-line="(\w+)"[^>]*? d="([^"]+)"/g)].map(([, id, d]) => ({ id, points: d.slice(1).split('L').map(p => p.split(' ').map(Number)) }));

test('axis steps are round numbers', () => {
  assert.deepEqual(ticks(25.8, 3), [0, 10, 20]); assert.deepEqual(ticks(4.3, 5), [0, 1, 2, 3, 4]); assert.deepEqual(ticks(0.9, 5), [0, 0.2, 0.4, 0.6, 0.8]); assert.deepEqual(ticks(4.55, 2), [0, 2, 4]);
});

test('the dot stands where both lines cross, and the words under it are the result', () => {
  for (const [system, words] of [['tank', '2.09 L/s at 18.1 m'], ['loop', null]]) {
    const state = sample(system), r = solve(state), c = draw(state), [x, y] = [c.x(r.values.flow), c.y(r.values.head)];
    for (const { id, points } of paths(c.svg)) {
      const i = points.findIndex(p => p[0] >= x), [a, b] = [points[i - 1], points[i]], at = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
      assert.ok(Math.abs(at - y) < 0.6, `${system} ${id}: line at ${at}, dot at ${y}`);
    }
    if (words) assert.ok(c.svg.includes(words));
    assert.match(c.summary, /meet at/);
  }
});

test('the line from before is drawn only where it differs, and says what changed', () => {
  const was = sample('tank'), now = change(was, { size: 50 }), c = draw(now, was);
  assert.deepEqual(c.keys.map(k => k.label), ['Pump', 'Pipe DN50', 'DN40 before']);
  assert.equal(draw(change(was, { pumpSpeed: 80 }), was).keys.at(-1).label, 'Pump at 100% before');
  assert.equal(draw(change(was, { valve: 50 }), was).keys.at(-1).label, 'Valve 100% before');
  assert.equal(draw(change(was, { price: 20 }), was).keys.length, 2);
});

test('off, shut, short and dry taps are shown as what they are', () => {
  const tank = sample('tank'), tap = sample('tap');
  assert.match(draw(change(tank, { pumpSpeed: 0 })).svg, /Pump is off/); assert.match(draw(change(tank, { valve: 0 })).svg, /Valve shut/);
  assert.match(draw(change(tank, { pumpSpeed: 60 })).svg, /never meet/); assert.match(draw(change(tap, { size: 32 })).svg, /m to spare/);
  assert.match(draw(tap).svg, /m missing/); assert.match(draw(change(tap, { demand: 9 })).svg, /Past the end of the pump/);
  assert.equal(draw(change(tank, { lift: '' })), null);
});

test('reading the chart gives the same numbers as the lines', () => {
  const state = sample('tank'), r = solve(state), c = draw(state), read = c.read(2);
  assert.equal(read.pump, r.lines.pump(2)); assert.equal(read.pipe, r.lines.pipe(2)); assert.equal(c.read(99).pump, null);
  assert.ok(Math.abs(c.flowAt(c.x(1.7)) - 1.7) < 1e-9); assert.ok(c.table.length >= 4);
});

test('nothing leaves the chart and nothing is broken, for 600 random systems', () => {
  let drawn = 0;
  for (const [i, state] of randomStates(600, 77).entries()) {
    const c = draw(state, i % 3 ? undefined : change(state, { pumpSpeed: 55 }));
    if (!c) continue;
    assert.ok(!/NaN|undefined|Infinity|null/.test(c.svg), JSON.stringify(state));
    for (const { id, points } of paths(c.svg)) for (const [x, y] of points) assert.ok(x >= c.plot.left - 0.6 && x <= c.plot.right + 0.6 && y >= c.plot.top - 0.6 && y <= c.plot.bottom + 0.6, `${id} ${x},${y} ${JSON.stringify(state)}`);
    drawn++;
  }
  assert.ok(drawn > 400, `only ${drawn}`);
});
