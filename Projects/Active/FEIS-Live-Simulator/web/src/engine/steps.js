// The worked steps behind every number. The tests evaluate each printed line and compare it with the result.
import * as W from './water.js';
import { K } from './model.js';
import { num, plain } from './text.js';

// Which step explains which number on the screen.
export const STEP_FOR = {
  flow: 'flow', waterSpeed: 'speed', head: 'head', power: 'power', costPerM3: 'cost', costPerHour: 'cost', fillMinutes: 'fill', npsh: 'suction',
  tapPressure: 'pressure', coolingCarried: 'carried', flowNeeded: 'needed',
};

const LIBRARY = 'FEIS formula library, ';
const five = x => plain(Number(x.toPrecision(5)));

export function steps(state, r) {
  const { inputs: n, values: v, parts, status } = r, list = [];
  if (!v || status === 'off') return list;
  const { system } = state, s = n.pumpSpeed / 100, rho = W.density(n.temp), { a, b, c } = parts.curve;
  const add = (id, name, value, answer, formula, numbers, source, note) => list.push({ id, name, value, answer, formula, numbers, source, ...(note && { note }) });
  const pumpLine = (id, name, flow, head) => add(id, name, head, `${num(head)} m`, 's² × A − B × s^(2 − C) × Q^C',
    `${five(s)}² × ${five(a)} \u2212 ${five(b)} × ${five(s)}^(2 \u2212 ${five(c)}) × ${five(flow)}^${five(c)}`, 'EPANET 2.2 manual, pump curve through three points; speed laws PMP-006 and PMP-007',
    `A, B and C come from your three points: no flow at ${plain(n.h0)} m, ${plain(n.q1)} L/s at ${plain(n.h1)} m, ${plain(n.q2)} L/s at ${plain(n.h2)} m.`);

  if (status === 'shut' || (status === 'short' && system !== 'tap')) {
    add('head', 'Head the pump reaches with no flow', v.head, `${num(v.head)} m`, 's² × A', `${five(s)}² × ${five(a)}`, `${LIBRARY}FEIS-F-PMP-007`);
    if (status === 'short') {
      add('short', 'Head that is missing', v.short, `${num(v.short)} m`, 'lift − head of the pump', `${five(parts.still)} \u2212 ${plain(Number(v.head.toPrecision(7)))}`, `${LIBRARY}FEIS-F-PMP-001`);
      add('lowest', 'Lowest speed that lifts', v.lowestSpeed, `${num(v.lowestSpeed, 1)}%`, '100 × √(lift ÷ A)', `100 × √(${five(parts.still)} ÷ ${five(a)})`, `${LIBRARY}FEIS-F-PMP-007`);
    }
    return list;
  }
  if (status === 'short') {
    if (v.beyond) return list;
    pumpLine('head', `Pump head at ${plain(n.demand)} L/s`, n.demand, v.head);
    const losses = v.short + v.head - n.tapHeight;
    add('short', 'Head that is missing', v.short, `${num(v.short)} m`, 'height + pipe losses − pump head', `${five(n.tapHeight)} + ${five(losses)} \u2212 ${five(v.head)}`, `${LIBRARY}FEIS-F-PMP-001`);
    return list;
  }

  const q = five(v.flow), speed = five(v.waterSpeed), g2 = `(2 × ${W.G})`, still = v.flow === 0;
  if (system === 'tap') add('flow', 'Water flow', v.flow, `${num(v.flow)} L/s`, 'what you typed under \u201cWater used at once\u201d', undefined, 'Your input');
  else add('flow', 'Water flow', v.flow, `${num(v.flow)} L/s`, 'the flow at which pump head and head needed are the same', undefined, 'Solved by halving the range until both agree',
    `Both give ${num(v.head)} m. The next steps show each side.`);
  add('speed', 'Water speed', v.waterSpeed, `${num(v.waterSpeed)} m/s`, '4 × Q ÷ (π × d²)', `4 × ${q} ÷ 1000 ÷ (π × (${five(n.bore)} ÷ 1000)²)`, `${LIBRARY}FEIS-F-PLB-010`);
  if (!still) {
    const re = five(v.re), f = plain(Number(v.factor.toPrecision(5)));
    add('re', 'Reynolds number', v.re, num(v.re, 0), 'ρ × v × d ÷ μ', `${five(rho)} × ${speed} × ${five(n.bore)} ÷ 1000 ÷ ${W.viscosity(n.temp).toPrecision(5)}`, `${LIBRARY}FEIS-F-GEN-006`,
      { laminar: 'Below 2,300: smooth flow.', uncertain: 'Between 2,300 and 4,000 the flow can go either way, so the pipe loss is uncertain.', turbulent: 'Above 4,000: turbulent flow.' }[v.regime]);
    if (v.regime === 'laminar') add('factor', 'Friction factor', v.factor, num(v.factor, 4), '64 ÷ Re', `64 ÷ ${re}`, `${LIBRARY}FEIS-F-PLB-016`);
    else {
      const second = 0.25 / Math.log10(n.roughness / n.bore / 3.7 + 5.74 / v.re ** 0.9) ** 2, gap = Math.abs(second - v.factor) / v.factor * 100;
      add('factor', 'Friction factor', v.factor, num(v.factor, 4), '1 ÷ (−2 × log10(ε ÷ d ÷ 3.7 + 2.51 ÷ (Re × √f)))²', `1 ÷ (\u22122 × log10(${five(n.roughness)} ÷ ${five(n.bore)} ÷ 3.7 + 2.51 ÷ (${re} × √(${f}))))²`,
        `${LIBRARY}FEIS-F-PLB-015 (Colebrook)`, `The answer is on both sides, so it is repeated until it stops changing. A second method (Swamee-Jain, FEIS-F-PLB-014) gives ${num(second, 4)}: ${num(gap, 1)}% apart.${gap > 10 ? ' That is a wide gap. Ask an engineer which one applies.' : ''}`);
    }
    add('friction', 'Head lost in straight pipe', v.friction, `${num(v.friction)} m`, 'f × L ÷ d × v² ÷ 2g', `${f} × ${five(n.length)} ÷ (${five(n.bore)} ÷ 1000) × ${speed}² ÷ ${g2}`, `${LIBRARY}FEIS-F-PLB-013 (Darcy-Weisbach)`);
    const valve = n.valveK === undefined ? '' : ` + ${five(n.valveK)} ÷ ${five(n.valve / 100)}²`;
    add('fittings', 'Head lost in fittings', v.fittings, `${num(v.fittings)} m`, 'all K added up × v² ÷ 2g', `(${n.elbows} × ${K.elbow} + ${n.gates} × ${K.gate} + ${five(n.otherK)}${valve}) × ${speed}² ÷ ${g2}`,
      `${LIBRARY}FEIS-F-PLB-017; K values from the EPANET 2.2 manual`, `Elbows, gate valves, other fittings${valve ? ', then the control valve. K ÷ opening² is a stand-in until you have the valve maker\u2019s data' : ''}.`);
  }
  if (system === 'loop') add('equipment', 'Head lost in coil and chiller', v.equipment, `${num(v.equipment)} m`, 'maker\u2019s loss × (flow ÷ maker\u2019s flow)²', `${five(n.equipLoss)} × (${q} ÷ ${five(n.equipFlow)})²`, 'Loss follows the square of the flow');

  if (system === 'tap') {
    pumpLine('head', 'Pump head', v.flow, v.head);
    const losses = v.friction + v.fittings;
    add('left', 'Head left at the top tap', v.tapHead, `${num(v.tapHead)} m`, 'pump head − height − pipe losses', `${five(v.head)} \u2212 ${five(n.tapHeight)} \u2212 ${five(losses)}`, `${LIBRARY}FEIS-F-PMP-001`);
    add('pressure', 'Pressure at the top tap', v.tapPressure, `${num(v.tapPressure, 1)} kPa`, 'ρ × g × head ÷ 1000', `${five(rho)} × ${W.G} × ${five(v.tapHead)} ÷ 1000`, `${LIBRARY}FEIS-F-GEN-005`, 'Pressure and head are different: 1 m of water is about 9.8 kPa.');
  } else {
    const extra = system === 'loop' ? five(v.equipment) : five(parts.still);
    add('head', 'Head the pipe needs at this flow', v.head, `${num(v.head)} m`, system === 'loop' ? 'coil and chiller + straight pipe + fittings' : 'lift + straight pipe + fittings', `${extra} + ${five(v.friction)} + ${five(v.fittings)}`, `${LIBRARY}FEIS-F-PMP-001`,
      system === 'loop' ? 'The height of the building is not in this sum. Water coming down lifts the water going up.' : undefined);
    pumpLine('pump', 'Head the pump gives at this flow', v.flow, v.head);
  }

  if (system === 'loop' && v.coolingCarried !== null) add('carried', 'Cooling the water can carry', v.coolingCarried, `${num(v.coolingCarried, 1)} kW`, 'Q × ρ ÷ 1000 × 4.186 × ΔT', `${q} × ${five(rho)} ÷ 1000 × 4.186 × ${five(n.deltaT)}`, `${LIBRARY}FEIS-F-MEC-011`);
  if (system === 'loop' && v.flowNeeded !== null) add('needed', 'Flow the cooling needs', v.flowNeeded, `${num(v.flowNeeded)} L/s`, 'cooling ÷ (ρ ÷ 1000 × 4.186 × ΔT)', `${five(n.cooling)} ÷ (${five(rho)} ÷ 1000 × 4.186 × ${five(n.deltaT)})`, `${LIBRARY}FEIS-F-MEC-011`);

  if (v.shaft !== null) {
    add('efficiency', 'Pump efficiency at this flow', v.efficiency, `${num(v.efficiency * 100, 1)}%`, 'best × (1 − (1 − Q ÷ (best flow × s))²)', `${five(n.bestEfficiency / 100)} × (1 \u2212 (1 \u2212 ${q} ÷ (${five(n.bestFlow)} × ${five(s)}))²)`, 'Assumed shape, a smooth hill through the best point', 'Use the maker\u2019s efficiency curve before you buy a pump.');
    add('shaft', 'Power at the pump shaft', v.shaft, `${num(v.shaft)} kW`, 'ρ × g × Q × H ÷ 1,000,000 ÷ efficiency', `${five(rho)} × ${W.G} × ${q} × ${five(v.head)} ÷ 1000000 ÷ ${five(v.efficiency)}`, `${LIBRARY}FEIS-F-PMP-003`);
  }
  if (v.power !== null) add('power', 'Electric power used', v.power, `${num(v.power)} kW`, 'shaft power ÷ motor efficiency', `${five(v.shaft)} ÷ ${five(n.motorEfficiency / 100)}`, `${LIBRARY}FEIS-F-PMP-004`);
  if (v.costPerHour !== null) {
    if (system === 'loop') add('cost', 'Cost of running', v.costPerHour, `₱${num(v.costPerHour)} per hour`, 'power × price', `${five(v.power)} × ${five(n.price)}`, `${LIBRARY}FEIS-F-PMP-011`);
    else add('cost', 'Cost of moving water', v.costPerM3, `₱${num(v.costPerM3)} per m³`, 'power × price ÷ (Q × 3.6)', `${five(v.power)} × ${five(n.price)} ÷ (${q} × 3.6)`, `${LIBRARY}FEIS-F-PMP-011`);
  }
  if (typeof v.fillMinutes === 'number') add('fill', 'Time to fill the roof tank', v.fillMinutes, `${num(v.fillMinutes, 1)} min`, 'tank size ÷ Q ÷ 60', `${five(n.tankVolume)} ÷ ${q} ÷ 60`, 'Volume divided by flow',
    `Full, this water weighs about ${num(n.tankVolume * rho / 1e6, n.tankVolume < 10000 ? 1 : 0)} tonnes. The structural engineer must know.`);
  if (v.npsh !== null) {
    const air = five(W.airPressure(n.altitude)), vapour = five(W.vapourPressure(n.temp));
    if (system === 'loop') add('suction', 'Suction head available (NPSH)', v.npsh, `${num(v.npsh)} m`, '(air pressure + gauge pressure − vapour pressure) × 1000 ÷ (ρ × g)', `(${air} + ${five(n.inletPressure)} \u2212 ${vapour}) × 1000 ÷ (${five(rho)} × ${W.G})`, `${LIBRARY}FEIS-F-PMP-005`);
    else add('suction', 'Suction head available (NPSH)', v.npsh, `${num(v.npsh)} m`, '(air pressure − vapour pressure) × 1000 ÷ (ρ × g) + water level − suction loss', `(${air} \u2212 ${vapour}) × 1000 ÷ (${five(rho)} × ${W.G}) + ${five(n.suctionLevel)} \u2212 ${five(v.suctionLoss)}`, `${LIBRARY}FEIS-F-PMP-005`);
  }
  return list;
}
