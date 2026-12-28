// Numbers to shapes, in metres. Both drawings, 3D and flat, are made from what this file returns.
// x runs right, y runs to the front left, z is up. The building is cut open at the front, along x = W and y = D.
// Pipes, pump, valve and tanks are drawn larger than life; heights and pipe length are to scale, or a note says so.
import { num, plain } from '../engine/text.js';

export const W = 8, D = 6;
const RISER = [W + 0.6, D + 0.6];     // the riser stands just outside the front corner
const PUMP_Z = 1, RUN_Z = 2.2;        // pump shaft, and the run from the pump to the riser
const TALLEST = 28;                   // the most lift that is drawn to scale
const LEAD = 1.5;                     // shortest suction pipe drawn
const GAP = 1.05;                     // between the two risers of a loop

const clamp = (v, low, high) => Math.min(high, Math.max(low, v));

// The piece inside the coil is part of the coil, not of the pipe.
const inCoil = (l, i) => l.coilIndex !== undefined && i === l.coilIndex + 1;

export const routeLength = l => l.route.reduce((sum, p, i) =>
  (i === 0 || inCoil(l, i) ? sum : sum + p.reduce((s, v, axis) => s + Math.abs(v - l.route[i - 1][axis]), 0)), 0);

// Elbows in the drawn pipe. A change of direction inside the pump or the coil is not an elbow.
export function routeTurns(l) {
  const axis = (a, b) => a.findIndex((v, i) => Math.abs(v - b[i]) > 1e-9);
  let turns = 0;
  for (let i = 1; i < l.route.length - 1; i++)
    if (i !== l.pumpIndex && !inCoil(l, i) && !inCoil(l, i + 1) && axis(l.route[i - 1], l.route[i]) !== axis(l.route[i], l.route[i + 1])) turns++;
  return turns;
}

// Bigger bore, thicker pipe, but never so thick that it hides the building.
const thicknessOf = bore => 0.9 * (1 - Math.exp(-bore / 62));

// Spreads the sideways part of the pipe over the three runs: pump to riser, along the top, and in.
function spread(total, ranges) {
  const least = ranges.reduce((s, r) => s + r[0], 0), most = ranges.reduce((s, r) => s + r[1], 0);
  const t = clamp((total - least) / (most - least), 0, 1);
  return ranges.map(([low, high]) => low + t * (high - low));
}

function storeysFor(height) {
  const count = Math.max(1, Math.round(height / 3)), h = height / count;
  return Array.from({ length: count }, (_, i) => ({ z: i * h, h }));
}

const box = (x0, x1, y0, y1, z0, z1, more = {}) => ({ x0, x1, y0, y1, z0, z1, ...more });

function furnish(floors, system) {
  return floors.flatMap(({ z }) => (system === 'loop'
    ? [box(1.2, 2.8, 0.5, 1.2, z + 0.68, z + 0.76), box(1.3, 1.4, 0.55, 1.15, z, z + 0.68), box(2.6, 2.7, 0.55, 1.15, z, z + 0.68),
      box(4.6, 6.2, 0.5, 1.2, z + 0.68, z + 0.76), box(4.7, 4.8, 0.55, 1.15, z, z + 0.68), box(6, 6.1, 0.55, 1.15, z, z + 0.68)]
    : [box(5.2, 6.8, 0.3, 2.3, z, z + 0.42), box(5.35, 6.65, 0.4, 0.8, z + 0.42, z + 0.56)]));
}

// Lower tank, or the chiller, and the pipe from it to the pump at [px, y].
function supply(px, waterZ, lead) {
  const [, y] = RISER, sx = px + 0.4 * lead, front = y - 0.6 * lead;
  const onGround = waterZ > 0.35 && waterZ <= 2.9, z0 = onGround ? 0 : waterZ - 1.1;
  const tank = box(sx - 1.1, sx + 1.4, front - 2.3, front, z0, onGround ? Math.max(1.5, waterZ + 0.45) : waterZ + 0.45, { level: waterZ });
  const straight = onGround && waterZ >= PUMP_Z + 0.15, out = straight ? PUMP_Z : z0 + 0.3;
  const points = [[sx, front, out], [sx, y, out]];
  if (!straight) points.push([sx, y, PUMP_Z]);
  return { tank, points };
}

const verticalDrawn = points => points.slice(1).reduce((s, p, i) => s + Math.abs(p[2] - points[i][2]), 0);

export function layout(system, n) {
  const [rx, ry] = RISER, notes = [], length = n.length;
  const typedRise = { tank: n.lift, tap: n.tapHeight, loop: n.height }[system], rise = Math.min(typedRise, TALLEST);
  const typedLevel = system === 'loop' ? 0.2 : n.suctionLevel ?? 0.2, waterZ = PUMP_Z + clamp(typedLevel, -10, 6);
  const lead = clamp(n.suctionLength ?? LEAD, LEAD, 4);
  const l = { system, thickness: thicknessOf(n.bore), floors: [], roof: 0, furniture: [], feeds: [], notes };
  let px;

  if (system === 'loop') {
    l.floors = storeysFor(rise); l.roof = rise;
    const zb = Math.max(rise - 0.6, RUN_Z + 0.6);
    const [a, c, d] = spread((length - 2 * zb - lead - 1.3 - 3 * GAP) / 2, [[2.3, 6.5], [1.4, 6.75], [1.4, 5.3]]);
    px = rx + a;
    const cx = rx - c, cy = ry - d, sx = px + 0.4 * lead, front = ry - 0.6 * lead, back = 0.5;
    l.source = box(sx - 1.2, sx + 2.2, front - 2.4, front, 0, 2, { chiller: true });
    l.coil = box(cx - GAP - 0.55, cx + 0.55, cy - 1.1, cy, zb - 0.45, zb + 0.35);
    l.route = [
      [sx, front, PUMP_Z], [sx, ry, PUMP_Z], [px, ry, PUMP_Z], [px, ry, RUN_Z], [rx, ry, RUN_Z], [rx, ry, zb], [cx, ry, zb], [cx, cy, zb],
      [cx - GAP, cy, zb], [cx - GAP, ry + GAP, zb], [rx, ry + GAP, zb], [rx, ry + GAP, back], [sx + 1.3, ry + GAP, back], [sx + 1.3, front, back],
    ];
    l.pumpIndex = 2; l.coilIndex = 7;
    l.dimension = { from: 0, to: rise };
  } else {
    const drawnFrom = supply(0, waterZ, lead).points, before = verticalDrawn([...drawnFrom, [0, ry, PUMP_Z]]);
    const outletZ = waterZ + rise;
    let zb, ranges, side;
    if (system === 'tank') {
      zb = Math.max(outletZ + 0.55, RUN_Z + 0.6);
      side = clamp(1.9 * Math.cbrt((n.tankVolume ?? 1000) / 1000), 1, 4.6);
      ranges = [[2.3, 6.5], [rx - (W - 0.2 - side / 2), rx - (0.2 + side / 2)], [ry - (D - 0.2 - side / 2), ry - (0.2 + side / 2)]];
      const roof = outletZ - 2.1;
      if (roof >= 2.2) { l.floors = storeysFor(roof); l.roof = roof; }
    } else {
      const floor = outletZ - 1.15;
      if (floor >= 2.2) {
        const below = Math.max(1, Math.round(floor / 3)), h = floor / below;
        l.floors = Array.from({ length: below + 1 }, (_, i) => ({ z: i * h, h }));
      } else l.floors = [{ z: 0, h: Math.max(3.4, outletZ + 1.2) }];
      const top = l.floors[l.floors.length - 1];
      l.roof = top.z + top.h;
      zb = l.roof - 0.5;
      ranges = [[2.3, 6.5], [rx - 4.2, rx - 1.2], [ry - 4, ry - 0.8]];
    }
    const [a, c, d] = spread(length - lead - before - (zb - PUMP_Z) - (zb - outletZ), ranges);
    px = rx + a;
    const tx = rx - c, ty = ry - d, from = supply(px, waterZ, lead);
    l.source = from.tank;
    l.route = [...from.points, [px, ry, PUMP_Z], [px, ry, RUN_Z], [rx, ry, RUN_Z], [rx, ry, zb], [tx, ry, zb], [tx, ty, zb], [tx, ty, outletZ]];
    l.pumpIndex = from.points.length;
    l.dimension = { from: waterZ, to: outletZ };
    if (system === 'tank') {
      let z0 = outletZ - 1.65;
      if (z0 < 0 && outletZ >= 0.9) z0 = 0;
      const z1 = outletZ - 0.15;
      l.roofTank = box(tx - side / 2, tx + side / 2, ty - side / 2, ty + side / 2, z0, z1, { level: z0 + 0.62 * (z1 - z0) });
      if (l.floors.length) {
        const over = l.roof + 0.2, wall = 0.14, basinY = 3.3;
        l.feeds.push([[tx, ty, z0], [tx, ty, over], [wall, ty, over], [wall, basinY, over], [wall, basinY, 1.3]].filter((p, i, all) => !i || p.some((v, k) => Math.abs(v - all[i - 1][k]) > 1e-6)));
        for (const { z } of l.floors) { l.feeds.push([[wall, basinY, z + 1.3], [0.45, basinY, z + 1.3]]); l.furniture.push(box(0.05, 0.75, 2.9, 3.7, z + 0.65, z + 0.9, { basin: true })); }
      }
    } else {
      l.basin = box(tx - 0.45, tx + 0.45, ty - 0.35, ty + 0.35, outletZ - 0.6, outletZ - 0.35, { basin: true });
      for (const { z, h } of l.floors.slice(0, -1)) {
        const y = z + h - 0.5;
        if (y > RUN_Z + 0.3) l.feeds.push([[rx, ry, y], [tx, ry, y], [tx, ty, y], [tx, ty, z + 1.15]]);
        else l.feeds.push([[rx, ry, RUN_Z + 0.3], [tx, ry, RUN_Z + 0.3], [tx, ty, RUN_Z + 0.3], [tx, ty, z + 1.15]]);
        l.furniture.push(box(tx - 0.45, tx + 0.45, ty - 0.35, ty + 0.35, z + 0.55, z + 0.8, { basin: true }));
      }
    }
    if (typedLevel < 0 && n.suctionLength != null && -typedLevel > n.suctionLength + 0.5)
      notes.push(`The water is ${plain(-typedLevel)} m below the pump, but the suction pipe is ${plain(n.suctionLength)} m long. Check both.`);
    if (waterZ !== PUMP_Z + typedLevel) notes.push(`The lower tank is drawn ${num(Math.abs(waterZ - PUMP_Z), 0)} m from the pump. The numbers use your ${plain(typedLevel)} m.`);
  }

  l.pump = [px, ry, PUMP_Z];
  if (system !== 'tap') l.valve = [rx + (px - rx) * 0.42, ry, RUN_Z];
  l.furniture.push(...furnish(l.floors, system));
  const front = system === 'loop' ? ry + GAP + 0.9 : ry + 1;
  l.ground = { x0: -1.3, x1: l.source.x1 + 0.6, y0: -0.9, y1: front };
  l.dimension.at = [-0.9, front - 0.6];
  l.size = { min: [-1.3, -0.9, Math.min(0, l.source.z0, l.roofTank?.z0 ?? 0, l.basin?.z0 ?? 0)], max: [l.ground.x1, front, Math.max(...l.route.map(p => p[2]), l.roof) + 0.4] };

  if (rise < typedRise) notes.push(`The building is drawn ${plain(rise)} m tall. The numbers use your ${plain(typedRise)} m.`);
  const drawn = routeLength(l), turns = routeTurns(l);
  if (Math.abs(drawn - length) > 0.05) notes.push(`The pipe is drawn ${num(drawn, 1)} m long. The numbers use your ${plain(length)} m.`);
  if (turns !== n.elbows) notes.push(`The drawing shows ${turns} turns. The numbers use your ${plain(n.elbows)}.`);
  return l;
}
