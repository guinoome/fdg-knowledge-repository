// The flat cut-open drawing: shown first, on phones without 3D, and in the report.
import { W, D } from './layout.js';
import { css } from './look.js';

const COS = Math.cos(Math.PI / 6);
const iso = ([x, y, z]) => [(x - y) * COS, (x + y) / 2 - z];

// Fits the drawing into width x height pixels, and tells where any point in metres lands.
export function projector(l, { width, height, inset = { left: 12, right: 12, top: 12, bottom: 12 } }) {
  const { ground: g, roof, size } = l, points = [
    [g.x0, g.y1, 0], [g.x1, g.y0, 0], [g.x1, g.y1, 0], [0, 0, roof], [0, D, roof], [W, 0, roof], ...l.route,
    ...[l.source, l.roofTank, l.coil].filter(Boolean).flatMap(b => [[b.x0, b.y0, b.z1], [b.x1, b.y0, b.z1], [b.x0, b.y1, b.z1], [b.x1, b.y1, b.z0]]),
    [l.dimension.at[0], l.dimension.at[1], size.min[2]],
  ].map(iso);
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const w = width - inset.left - inset.right, h = height - inset.top - inset.bottom, scale = Math.min(w / (x1 - x0), h / (y1 - y0));
  const left = inset.left + (w - (x1 - x0) * scale) / 2 - x0 * scale, top = inset.top + (h - (y1 - y0) * scale) / 2 - y0 * scale;
  const project = p => { const [x, y] = iso(p); return [left + x * scale, top + y * scale]; };
  project.scale = scale;
  return project;
}

export function drawFlat(l, look, view) {
  const P = projector(l, view), s = P.scale, f = v => v.toFixed(1), at = p => P(p).map(f).join(' ');
  const poly = (points, fill, stroke = '#C3CEDB', more = '') => `<path d="M${points.map(at).join('L')}Z" fill="${fill}" stroke="${stroke}" stroke-width="0.8" stroke-linejoin="round"${more}/>`;
  const line = (points, stroke, width, more = '') => `<path d="M${points.map(at).join('L')}" fill="none" stroke="${stroke}" stroke-width="${f(width)}" stroke-linejoin="round" stroke-linecap="round"${more}/>`;
  const solid = ({ x0, x1, y0, y1, z0, z1 }, [top, left, right], stroke, more = '') =>
    poly([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], left, stroke, more) +
    poly([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], right, stroke, more) +
    poly([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], top, stroke, more);
  const WATER = ['#8EC1E6', '#5C9FD0', '#4A8DC0'], GLASS = ['#E3EEF8', '#CFE1F1', '#C0D6EA'], STEEL = ['#CBD5E1', '#AEBBCB', '#9DACBF'], SLAB = ['#F5F7FA', '#D3DBE6', '#C3CEDB'], TEAL = ['#2A9D8F', '#0F766E', '#0B5F58'];
  const tank = t => solid({ ...t, z1: t.level }, WATER, '#3B7CAE') + solid(t, GLASS, '#7C9AB8', ' fill-opacity="0.35"');
  const legs = (b, foot) => (b.z0 - foot > 0.12 ? [[b.x0, b.y0], [b.x1 - 0.2, b.y0], [b.x0, b.y1 - 0.2], [b.x1 - 0.2, b.y1 - 0.2]].map(([x, y]) => solid({ x0: x, x1: x + 0.2, y0: y, y1: y + 0.2, z0: foot, z1: b.z0 }, STEEL, '#8595AA')).join('') : '');
  const g = l.ground, below = l.size.min[2] < -0.1, roofSeeThrough = l.system !== 'tank';
  let out = '';

  if (below && l.source.level < 0) out += tank(l.source);
  if (l.roofTank && l.roofTank.z1 < 0) out += tank(l.roofTank);
  out += poly([[g.x0, g.y0, 0], [g.x1, g.y0, 0], [g.x1, g.y1, 0], [g.x0, g.y1, 0]], '#E6ECF3', '#D3DCE7', below ? ' fill-opacity="0.45"' : '');

  l.floors.forEach(({ z, h }, i) => {
    out += poly([[0, 0, z], [W, 0, z], [W, 0, z + h], [0, 0, z + h]], '#FBFCFE', '#D3DCE7') + poly([[0, 0, z], [0, D, z], [0, D, z + h], [0, 0, z + h]], '#EFF3F8', '#D3DCE7');
    for (const x of [1.4, 5]) out += poly([[x, 0, z + 0.3 * h], [x + 1.7, 0, z + 0.3 * h], [x + 1.7, 0, z + 0.78 * h], [x, 0, z + 0.78 * h]], '#DCEAF6', '#B9CDE0');
    for (const b of l.furniture.filter(b => b.z0 >= z - 1e-6 && b.z0 < z + h - 1e-6)) out += solid(b, b.basin ? ['#FFFFFF', '#DDE5EE', '#CFD9E4'] : ['#F1F4F8', '#DEE5ED', '#D1DAE4'], '#A9B8C9');
    for (const feed of l.feeds.filter(p => Math.min(...p.map(q => q[2])) >= z - 1e-6 && Math.min(...p.map(q => q[2])) < z + h - 1e-6 && Math.max(...p.map(q => q[2])) <= z + h)) out += line(feed, '#8DB9DA', Math.max(1.4, 0.09 * s));
    const top = i === l.floors.length - 1 && roofSeeThrough;
    if (top && l.basin) out += solid(l.basin, ['#FFFFFF', '#DDE5EE', '#CFD9E4'], '#8FA1B5');
    if (top && l.coil) out += solid(l.coil, ['#FFFFFF', '#DDE5EE', '#CFD9E4'], '#8FA1B5');
    out += solid({ x0: 0, x1: W, y0: 0, y1: D, z0: z + h - 0.2, z1: z + h }, SLAB, '#B4C1D0', top ? ' fill-opacity="0.35"' : '');
  });
  if (!l.floors.length && l.basin) out += solid(l.basin, ['#FFFFFF', '#DDE5EE', '#CFD9E4'], '#8FA1B5');
  for (const feed of l.feeds.filter(p => l.system === 'tank' && Math.max(...p.map(q => q[2])) > l.roof)) out += line(feed.filter(p => p[2] >= l.roof), '#8DB9DA', Math.max(1.4, 0.09 * s));

  if (l.roofTank && l.roofTank.z1 >= 0) out += legs(l.roofTank, l.roof) + tank(l.roofTank);
  if (l.source.chiller) {
    const c = l.source;
    out += solid(c, ['#EEF2F7', '#CBD5E1', '#B9C5D3'], '#8595AA');
    for (const x of [0.27, 0.73]) { const [cx, cy] = P([c.x0 + (c.x1 - c.x0) * x, (c.y0 + c.y1) / 2, c.z1]); out += `<ellipse cx="${f(cx)}" cy="${f(cy)}" rx="${f(0.72 * s)}" ry="${f(0.42 * s)}" fill="#94A3B8" stroke="#64748B" stroke-width="0.8"/>`; }
  } else if (!(below && l.source.level < 0)) out += legs(l.source, 0) + tank(l.source);

  const [px, py, pz] = l.pump, [cx, cy] = P([px + 0.2, py + 0.1, pz]);
  out += solid({ x0: px - 1.6, x1: px + 0.6, y0: py - 0.55, y1: py + 0.55, z0: 0, z1: 0.28 }, STEEL, '#8595AA');
  out += solid({ x0: px - 1.5, x1: px - 0.35, y0: py - 0.42, y1: py + 0.42, z0: 0.45, z1: 1.4 }, TEAL, '#0B4F49');
  out += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(0.64 * s)}" fill="${TEAL[1]}" stroke="#0B4F49"/>`;

  const colour = css(look.colour), w = Math.max(3, l.thickness * s), coil = l.coilIndex, runs = coil === undefined ? [l.route] : [l.route.slice(0, coil + 1), l.route.slice(coil + 1)];
  for (const run of runs) out += line(run, '#FFFFFF', w + 3) + line(run, colour, w);
  out += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(0.24 * s)}" fill="#CCF0EA"/>`;
  if (look.flowing) for (const run of runs) for (let i = 1; i < run.length; i++) {
    const a = run[i - 1], b = run[i], length = Math.hypot(...b.map((v, k) => v - a[k])), count = Math.floor((length - 0.6) / 1.5), [x0, y0] = P(a), [x1, y1] = P(b), angle = Math.atan2(y1 - y0, x1 - x0) * 180 / Math.PI;
    for (let k = 1; k <= count; k++) { const t = k / (count + 1), c = Math.max(1.8, w * 0.3); out += `<path d="M${f(-c * 0.6)} ${f(-c)}L${f(c * 0.6)} 0L${f(-c * 0.6)} ${f(c)}" transform="translate(${f(x0 + (x1 - x0) * t)} ${f(y0 + (y1 - y0) * t)}) rotate(${f(angle)})" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>`; }
  }
  if (l.valve) { // the handle lies along the pipe when open and across it when shut
    const [vx, vy] = P(l.valve), turn = (1 - look.valve) * Math.PI / 2, tip = P([l.valve[0] + 0.85 * Math.cos(turn), l.valve[1] + 0.85 * Math.sin(turn), l.valve[2] + 0.55]), hub = P([l.valve[0], l.valve[1], l.valve[2] + 0.55]);
    out += `<circle cx="${f(vx)}" cy="${f(vy)}" r="${f(w * 0.62 + 1.5)}" fill="#334155" stroke="#FFFFFF" stroke-width="1.2"/><path d="M${f(vx)} ${f(vy)}L${hub.map(f).join(' ')}L${tip.map(f).join(' ')}" fill="none" stroke="#334155" stroke-width="${f(Math.max(2.4, 0.16 * s))}" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  const out0 = l.route[l.route.length - 1], drop = l.roofTank ? l.roofTank.level : l.basin ? l.basin.z1 : null;
  if (drop !== null && look.flowing && drop < out0[2]) out += line([out0, [out0[0], out0[1], drop]], '#8EC1E6', Math.max(1.5, w * (l.basin ? 0.45 * look.tap : 0.55)));

  const [dx, dy] = l.dimension.at, low = P([dx, dy, l.dimension.from]), high = P([dx, dy, l.dimension.to]);
  out += `<path d="M${f(low[0])} ${f(low[1])}V${f(high[1])}M${f(low[0] - 5)} ${f(low[1])}h10M${f(high[0] - 5)} ${f(high[1])}h10" stroke="#475569" stroke-width="1.2" fill="none"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${view.width} ${view.height}" width="${view.width}" height="${view.height}" aria-hidden="true" focusable="false">${out}</svg>`;
}
