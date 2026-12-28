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

test('the label keeps inside the chart, however wide the letters are, and is never squeezed', () => {
  const said = { ok: '2.09 L/s at 18.1 m', short: 'The lines never meet', shut: 'Valve shut, no flow', off: 'Pump is off' };
  for (const each of [5, 7, 9, 12, 18]) for (const changes of [{}, { pumpSpeed: 75 }, { valve: 0 }, { pumpSpeed: 0 }]) {
    const state = change(sample('tank'), changes), result = solve(state), measure = text => text.length * each, c = chart({ state, result, ...box, measure }), lines = [...c.svg.matchAll(/<text class="point" x="([\d.]+)" y="([\d.]+)"([^>]*)>([^<]+)</g)];
    assert.equal(lines.map(m => m[4]).join(' '), said[result.status]); assert.doesNotMatch(c.svg, /textLength/);
    lines.forEach(([, x, y, , text], i) => { const from = Number(x), to = from + measure(text), where = `letters ${each} wide, "${text}": ${from} to ${to} in ${c.plot.left} to ${c.plot.right}`; assert.ok(from >= c.plot.left && to <= c.plot.right + 0.1, where); assert.ok(Number(y) > c.plot.top + 10 && Number(y) < c.plot.bottom, where); if (i) assert.ok(Number(y) - Number(lines[i - 1][2]) >= 15, where); });
  }
});

test('the line down to the axis never runs through the words, or 18.1 could be read as 181', () => {
  let covered = 0;
  for (const each of [5, 7, 9, 12, 18]) for (const valve of [100, 60, 30, 10]) for (const system of ['tank', 'tap', 'loop']) {
    const state = change(sample(system), { valve }), result = solve(state), c = chart({ state, result, ...box, measure: text => text.length * each }), drop = c.svg.match(/<path d="([^"]+)" data-drop/);
    if (!drop) continue;
    const pieces = [...drop[1].matchAll(/M([\d.]+) ([\d.]+)V([\d.]+)/g)].map(m => m.slice(1).map(Number)); assert.equal(pieces[pieces.length - 1][2], c.plot.bottom, 'it no longer reaches the axis');
    for (const [, x, y, text] of c.svg.matchAll(/<text class="point" x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]+)</g)) for (const [at, from, to] of pieces) {
      const over = at > Number(x) - 1 && at < Number(x) + text.length * each + 1; if (over) covered++;
      assert.ok(from <= to, `${system} ${valve}%: the line runs upwards`); assert.ok(!over || to <= Number(y) - 11 || from >= Number(y) + 2, `${system} ${valve}%, letters ${each} wide: the line from ${from} to ${to} runs through "${text}" at ${y}`);
    }
  }
  assert.ok(covered > 5, 'no example has its words over the line, so this proves nothing');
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
