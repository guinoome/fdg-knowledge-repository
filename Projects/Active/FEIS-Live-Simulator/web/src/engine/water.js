// Water, pipe, pump and suction formulas. No screen code belongs in this file.
// Units: flow L/s, bore and roughness mm, length and head m, temperature °C, pressure kPa, power kW.
// Pump speed and efficiency are fractions, 0 to 1. Formula records: FEIS-F-GEN, FEIS-F-PLB and FEIS-F-PMP.

export const G = 9.80665;

export const density = temp =>
  1000 * (1 - (temp + 288.9414) * (temp - 3.9863) ** 2 / (508929.2 * (temp + 68.12963)));

export const viscosity = temp => 2.414e-5 * 10 ** (247.8 / (temp + 133.15));

export function vapourPressure(temp) {
  const t = temp + 273.15;
  return Math.exp(-5800.2206 / t + 1.3914993 - 0.048640239 * t + 4.1764768e-5 * t * t - 1.4452093e-8 * t ** 3 + 6.5459673 * Math.log(t)) / 1000;
}

export const airPressure = altitude => 101.325 * (1 - 2.25577e-5 * altitude) ** 5.2559;

// Pressure and head are different things. These two are the only place where one becomes the other.
export const toHead = (kpa, temp) => kpa * 1000 / ((temp === null ? 1000 : density(temp)) * G);
export const toKpa = (head, temp) => head * density(temp) * G / 1000;

export function frictionFactor(re, relativeRoughness) {
  if (re < 2300) return 64 / re;
  // Colebrook, started from Swamee-Jain and repeated until it stops changing.
  let x = -2 * Math.log10(relativeRoughness / 3.7 + 5.74 / re ** 0.9);
  for (let i = 0; i < 50; i++) {
    const next = -2 * Math.log10(relativeRoughness / 3.7 + 2.51 * x / re);
    if (Math.abs(next - x) < 1e-12) return 1 / next ** 2;
    x = next;
  }
  return 1 / x ** 2;
}

export const waterSpeed = (flow, bore) => flow / 1000 / (Math.PI * (bore / 1000) ** 2 / 4);

export function pipe({ flow, bore, length, roughness, temp, k }) {
  if (flow === 0) return { speed: 0, re: 0, factor: 0, regime: 'still', friction: 0, fittings: 0, total: 0 };
  const speed = waterSpeed(flow, bore);
  const re = density(temp) * speed * (bore / 1000) / viscosity(temp);
  const factor = frictionFactor(re, roughness / bore);
  const velocityHead = speed ** 2 / (2 * G);
  const friction = factor * length / (bore / 1000) * velocityHead;
  const fittings = k * velocityHead;
  const regime = re < 2300 ? 'laminar' : re < 4000 ? 'uncertain' : 'turbulent';
  return { speed, re, factor, regime, friction, fittings, total: friction + fittings };
}

// A pump line H = a - b * Q^c through three points: no flow, middle, far end. null when no real pump looks like that.
export function fitPump([[q0, h0], [q1, h1], [q2, h2]]) {
  if (![q0, h0, q1, h1, q2, h2].every(Number.isFinite)) return null;
  if (q0 !== 0 || !(q1 > 0 && q2 > q1) || !(h0 > h1 && h1 > h2 && h2 >= 0)) return null;
  const c = Math.log((h0 - h2) / (h0 - h1)) / Math.log(q2 / q1);
  const b = (h0 - h1) / q1 ** c;
  if (!(c > 0 && c <= 20) || !Number.isFinite(b)) return null;
  return { a: h0, b, c, maxFlow: q2 };
}

// Speed laws: flow follows speed, head follows speed squared.
export const pumpHead = ({ a, b, c }, flow, speed) => speed ** 2 * a - b * speed ** (2 - c) * flow ** c;

// best = { flow, efficiency } of the pump at full speed. The curve is an assumed parabola through that point.
export const pumpEfficiency = (best, flow, speed) =>
  Math.max(0, best.efficiency * (1 - (1 - flow / (best.flow * speed)) ** 2));

// Where the pump line meets the pipe line, or how many metres the pump is short of starting any flow.
export function workingPoint(curve, speed, systemHead) {
  const short = systemHead(0) - pumpHead(curve, 0, speed);
  if (short >= 0) return { short };
  let low = 0, high = speed * (curve.a / curve.b) ** (1 / curve.c);
  for (let i = 0; i < 80 && high - low > 1e-13 * high; i++) {
    const middle = (low + high) / 2;
    if (pumpHead(curve, middle, speed) > systemHead(middle)) low = middle; else high = middle;
  }
  const flow = (low + high) / 2;
  return { flow, head: pumpHead(curve, flow, speed) };
}

export const suctionHead = ({ altitude, temp, level, loss }) =>
  toHead(airPressure(altitude) - vapourPressure(temp), temp) + level - loss;

export const shaftPower = ({ flow, head, efficiency, density: rho }) => rho * G * flow * head / 1e6 / efficiency;
