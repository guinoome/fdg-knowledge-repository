// Random systems for the tests. Run directly, it prints them with the app's own answers for second_opinion.py. Same seed, same cases.
import { pathToFileURL } from 'node:url';
import { SIZES, sample, change, solve } from '../web/src/engine/model.js';

export function randomStates(count, seed) {
  const random = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const between = (low, high, places = 3) => Number((low + (high - low) * random()).toFixed(places));
  const pick = list => list[Math.floor(random() * list.length)];
  const states = [];
  while (states.length < count) {
    const system = pick(['tank', 'tap', 'loop']), rise = between(0, 40), q1 = between(0.4, 4), h0 = between(8, 60), h1 = h0 * between(0.6, 0.95);
    const set = {
      size: pick(SIZES).dn, pumpSpeed: pick([100, 100, between(60, 100)]), length: between(rise * (system === 'loop' ? 2 : 1) + 3, 150), roughness: pick([0.0015, 0.045, 0.15, between(0, 1)]),
      elbows: Math.floor(random() * 15), gates: Math.floor(random() * 5), otherK: between(0, 8), h0, q1, h1: Number(h1.toFixed(3)), q2: Number((q1 * between(1.3, 2.2)).toFixed(3)), h2: Number((h1 * between(0, 0.8)).toFixed(3)),
      bestEfficiency: between(30, 85), bestFlow: between(q1 * 0.8, q1 * 1.4), motorEfficiency: between(60, 95), price: between(5, 20),
      npshNeeded: pick(['', between(0.5, 6)]), npshMargin: between(0, 1.5), maxSpeed: between(0.6, 3), temp: between(4, 60), altitude: between(0, 2000),
    };
    if (system === 'tank') Object.assign(set, { lift: rise, valve: pick([100, between(8, 100)]), valveK: between(0, 20), tankVolume: between(200, 5000) });
    if (system === 'tap') Object.assign(set, { tapHeight: rise, demand: between(0, q1 * 1.5), tapNeeded: between(0, 250) });
    if (system === 'loop') Object.assign(set, { height: rise, valve: pick([100, between(8, 100)]), valveK: between(0, 20), cooling: between(1, 80), deltaT: between(3, 8), equipLoss: between(0, 8), equipFlow: between(0.3, 4), inletPressure: between(-20, 300) });
    if (system !== 'loop') Object.assign(set, { suctionLevel: between(-7, 4), suctionLength: between(0.5, 3), suctionK: between(0, 4) });
    const state = change(sample(system), set);
    if (solve(state).status !== 'wrong') states.push(state); // pump points that make no line are refused on purpose
  }
  return states;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(randomStates(300, Number(process.argv[2] ?? 20261228)).map(state => {
    const r = solve(state);
    return { system: state.system, inputs: state.values, status: r.status, values: r.values, checks: r.checks.map(c => [c.id, c.result]), verdict: r.verdict.kind };
  })));
}
