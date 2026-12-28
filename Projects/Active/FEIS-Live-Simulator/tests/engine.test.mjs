import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as W from '../web/src/engine/water.js';

const library = JSON.parse(fs.readFileSync(new URL('./fixtures/library-answers.json', import.meta.url), 'utf8')).cases;
const near = (got, want, tolerance, what) =>
  assert.ok(Math.abs(got - want) <= tolerance * Math.max(Math.abs(want), 1e-12), `${what}: got ${got}, expected ${want}`);

test('pipe friction gives the library\'s published answers', () => {
  for (const { inputs: i, results: r } of library['pipe-friction']) {
    const p = W.pipe({ flow: i.q, bore: i.d, length: i.len, roughness: i.rough, temp: i.t, k: 0 });
    near(p.speed, r.v, 1e-6, 'speed'); near(p.re, r.re, 1e-6, 'Reynolds number'); near(p.friction, r.head, 1e-6, 'head lost');
    near(W.toKpa(p.friction, i.t), r.kpa, 1e-6, 'pressure lost');
  }
});

test('suction head gives the library\'s published answers', () => {
  for (const { inputs: i, results: r } of library.npsh)
    near(W.suctionHead({ altitude: i.z, temp: i.t, level: i.level, loss: i.loss }), r.avail, 1e-6, 'NPSH available');
});

test('shaft power gives the library\'s published answers', () => {
  for (const { inputs: i, results: r } of library['pump-power'])
    near(W.shaftPower({ flow: i.q, head: i.head, efficiency: i.pe / 100, density: 1000 }), r.shaft, 1e-6, 'shaft power');
});

test('a slower pump follows the speed laws the library publishes', () => {
  const curve = W.fitPump([[0, 60], [18, 45], [32, 20]]);
  for (const { inputs: i, results: r } of library.affinity) {
    const s = i.s2 / i.s1;
    near(i.q1 * s, r.q2, 1e-6, 'flow');
    near(W.pumpHead(curve, 10 * s, s), W.pumpHead(curve, 10, 1) * s * s, 1e-9, 'head follows speed squared at the matching flow');
    near(r.h2, i.h1 * s * s, 1e-6, 'published head');
  }
});

test('CORE R01: 500 US gpm at 100 psi and 80% needs 36.46 hp, not 15.78', () => {
  const flow = 500 * 3.785411784 / 60, head = W.toHead(100 * 6.894757293168, null);
  near(head, 70.307, 1e-4, 'head in metres');
  near(W.shaftPower({ flow, head, efficiency: 0.8, density: 1000 }) / 0.745699872, 36.46, 1e-3, 'horsepower');
});

test('flow types: still, laminar, uncertain, turbulent', () => {
  const at = flow => W.pipe({ flow, bore: 40.9, length: 10, roughness: 0.15, temp: 28, k: 1 });
  assert.equal(at(0).regime, 'still'); assert.equal(at(0).total, 0);
  assert.equal(at(0.03).regime, 'laminar'); near(at(0.03).factor, 64 / at(0.03).re, 1e-12, 'laminar factor');
  assert.equal(at(0.08).regime, 'uncertain');
  assert.equal(at(2).regime, 'turbulent');
});

test('a pump line passes through the three typed points', () => {
  const c = W.fitPump([[0, 23], [2, 18.5], [3.5, 9.5]]);
  near(c.a, 23, 1e-12, 'a'); near(c.b, 1.1541, 1e-4, 'b'); near(c.c, 1.9632, 1e-4, 'c'); assert.equal(c.maxFlow, 3.5);
  near(W.pumpHead(c, 2, 1), 18.5, 1e-9, 'second point'); near(W.pumpHead(c, 3.5, 1), 9.5, 1e-9, 'third point');
});

test('impossible pump points give no line', () => {
  for (const bad of [
    [[0, 18], [2, 20], [3.5, 9.5]],      // head rises
    [[0, 23], [2, 23], [3.5, 9.5]],      // flat start
    [[0, 23], [2, 18.5], [2, 9.5]],      // same flow twice
    [[0, 23], [3.5, 9.5], [2, 18.5]],    // wrong order
    [[0.5, 23], [2, 18.5], [3.5, 9.5]],  // first point is not at zero flow
    [[0, 23], [2, 18.5], [3.5, -1]],     // negative head
    [[0, 23], [2, NaN], [3.5, 9.5]],
    [[0, 23], [2, 22.999], [2.01, 1]],   // too sharp to be a real pump line
  ]) assert.equal(W.fitPump(bad), null, JSON.stringify(bad));
});

test('the working point is where both lines meet, or how much head is missing', () => {
  const c = W.fitPump([[0, 23], [2, 18.5], [3.5, 9.5]]);
  const p = W.workingPoint(c, 1, q => 13 + q * q);
  near(W.pumpHead(c, p.flow, 1), 13 + p.flow ** 2, 1e-9, 'both lines at the same head'); near(p.head, 13 + p.flow ** 2, 1e-9, 'head');
  near(W.workingPoint(c, 0.75, () => 13).short, 13 - 0.5625 * 23, 1e-9, 'metres missing');
  assert.equal(W.workingPoint(c, 0.75, () => 13).flow, undefined);
});

test('water properties match reference values', () => {
  near(W.density(20), 998.2, 1e-4, 'density at 20 °C'); near(W.viscosity(20), 0.001002, 0.005, 'viscosity at 20 °C');
  near(W.vapourPressure(28), 3.782, 0.002, 'vapour pressure at 28 °C'); near(W.airPressure(500), 95.461, 1e-4, 'air pressure at 500 m');
});
