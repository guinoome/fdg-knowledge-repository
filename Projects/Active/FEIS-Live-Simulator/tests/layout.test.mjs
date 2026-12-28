import test from 'node:test';
import assert from 'node:assert/strict';
import { SYSTEMS, sample, change, solve } from '../web/src/engine/model.js';
import { layout, routeLength, routeTurns } from '../web/src/view/layout.js';

const draw = (system, changes = {}) => { const r = solve(change(sample(system), changes)); return layout(system, r.inputs); };
const close = (a, b, what) => assert.ok(Math.abs(a - b) < 1e-6, `${what}: ${a} is not ${b}`);
const end = l => l.route.at(-1);

test('the roof tank sample is drawn from its numbers: 28.0 m of pipe, 13.0 m up, 6 turns', () => {
  const l = draw('tank');
  close(routeLength(l), 28, 'pipe drawn'); close(end(l)[2] - l.source.level, 13, 'lift drawn'); assert.equal(routeTurns(l), 6);
  assert.equal(l.floors.length, 4); assert.deepEqual(l.notes, []);
});

test('the other samples are drawn from their numbers too', () => {
  const tap = draw('tap'), loop = draw('loop');
  close(routeLength(tap), 32, 'pipe drawn'); close(end(tap)[2] - tap.source.level, 11.5, 'tap height drawn'); assert.equal(routeTurns(tap), 6);
  close(routeLength(loop), 60, 'loop drawn'); close(loop.roof, 13, 'building drawn'); assert.equal(routeTurns(loop), 9);
  assert.deepEqual([tap.notes, loop.notes], [[], []]);
});

test('changing only the pipe size changes only the thickness', () => {
  const { thickness: a, ...rest } = draw('tank'), { thickness: b, ...other } = draw('tank', { size: 50 });
  assert.deepEqual(rest, other); assert.ok(b > a);
});

test('more lift gives a taller building, more pipe moves things apart', () => {
  assert.ok(draw('tank', { lift: 19, length: 40 }).floors.length > 4);
  assert.ok(draw('tank', { length: 32 }).pump[0] > draw('tank').pump[0]);
});

test('what cannot be drawn to scale is said', () => {
  const long = draw('tank', { length: 200 });
  assert.ok(routeLength(long) < 60); assert.match(long.notes.join(' '), /200 m/);
  assert.match(draw('tank', { lift: 100, length: 150 }).notes.join(' '), /100 m/);
  assert.match(draw('tank', { elbows: 10 }).notes.join(' '), /6 turns.*10/);
  assert.match(draw('tank', { length: 13.2, lift: 13, suctionLength: 0.1 }).notes.join(' '), /13\.2 m/);
  assert.match(draw('tank', { suctionLevel: -8 }).notes.join(' '), /suction pipe/i);
});

test('any allowed input gives a drawing without broken shapes', () => {
  let seed = 7; const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647, between = (a, b) => a + (b - a) * random();
  for (let i = 0; i < 1500; i++) {
    const system = Object.keys(SYSTEMS)[i % 3], rise = [between(0, 12), between(0, 60), between(0, 200), 0][i % 4];
    const set = { length: Math.max(2, rise) * 2 + between(0.1, i % 2 ? 40 : 800) + 1, bore: between(1, 1000), elbows: Math.floor(between(0, 40)) };
    if (system === 'tank') Object.assign(set, { lift: rise, tankVolume: between(1, 1e6) });
    if (system === 'tap') set.tapHeight = rise;
    if (system === 'loop') set.height = Math.max(2, rise);
    if (system !== 'loop') Object.assign(set, { suctionLevel: i % 5 ? between(-50, 100) : '', suctionLength: between(0, 1) });
    const r = solve(change(sample(system), set));
    assert.equal(r.problems.length, 0, JSON.stringify([set, r.problems]));
    const l = layout(system, r.inputs), where = JSON.stringify(set);
    const boxes = [l.ground, l.source, l.roofTank, l.chiller, l.coil, l.basin, ...l.furniture].filter(Boolean);
    for (const b of boxes) assert.ok(b.x1 > b.x0 && b.y1 > b.y0 && (b.z1 === undefined || b.z1 > b.z0), `box turned inside out ${where}`);
    assert.doesNotMatch(JSON.stringify(l), /null|NaN/, where);
    for (let k = 1; k < l.route.length; k++) {
      const step = l.route[k].map((v, axis) => Math.abs(v - l.route[k - 1][axis])).filter(v => v > 1e-9);
      assert.equal(step.length, 1, `pipe is not square to the building at ${k} ${where}`);
      assert.ok(step[0] >= l.thickness * 0.6, `pipe piece ${k} is too short to draw: ${step[0]} ${where}`);
    }
    assert.ok(l.floors.length <= 12 && l.roof <= 45, `too tall to draw ${l.floors.length} ${l.roof} ${where}`);
    if (Math.abs(routeLength(l) - set.length) > 0.06) assert.ok(l.notes.length, `drawn ${routeLength(l)} without a note ${where}`);
    if (l.source && !l.source.chiller) assert.ok(l.source.level > l.source.z0 && l.source.level < l.source.z1, `water outside its tank ${where}`);
    if (l.roofTank) assert.ok(l.roofTank.level < end(l)[2] && l.roofTank.z1 <= end(l)[2] + 1e-9, `no air gap at the tank inlet ${where}`);
  }
});
