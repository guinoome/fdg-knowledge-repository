// The chart: what the pump gives against what the pipe needs. Pure: a result in, SVG text and readings out.
import { num, plain } from '../engine/text.js';

export const COLOUR = { pump: '#9D174D', pipe: '#0369A1', before: '#94A3B8' };
const STEPS = 44;

// Round axis steps: 1, 2 or 5 times a power of ten, and never a lonely zero.
export function ticks(most, count) {
  const raw = most / count, power = 10 ** Math.floor(Math.log10(raw)), steps = [1, 2, 5, 10].map(m => m * power), step = steps.find(s => s >= raw * (1 - 1e-9) && s <= most) ?? steps.filter(s => s <= most).pop();
  return Array.from({ length: Math.floor(most / step + 1e-9) + 1 }, (_, i) => Number((i * step).toPrecision(12)));
}

const pipeName = (size, n) => (size ? `DN${size}` : `${plain(n.bore)} mm`);
const differs = (f, g, most) => [0.1, 0.5, 0.9].some(t => Math.abs(f(t * most) - g(t * most)) > 1e-6);

function changed(state, n, was) {
  const b = was.result.inputs;
  if (n.bore !== b.bore) return `${pipeName(was.state.size, b)} before`;
  if (n.pumpSpeed !== b.pumpSpeed) return `Pump at ${plain(b.pumpSpeed)}% before`;
  if (n.valve !== undefined && n.valve !== b.valve) return `Valve ${plain(b.valve)}% before`;
  return 'Before';
}

// `measure` gives the real width of a text on the page. Without a page it is estimated.
export function chart({ state, result: r, before, width, height, em = 1, measure = text => text.length * 7 * em }) {
  if (!r.lines) return null;
  const { lines, values: v, inputs: n, status, parts: { curve } } = r, on = status !== 'off', tap = state.system === 'tap';
  const pumpLast = (curve.a / curve.b) ** (1 / curve.c);
  const xMost = Math.max(Math.min(pumpLast, n.q2 * 1.3), v.flow * 1.15, (n.demand ?? 0) * 1.15), yMost = Math.max(curve.a * 1.12, lines.still * 1.15);
  const yTicks = ticks(yMost, 4), left = (12 + 7 * plain(yTicks[yTicks.length - 1]).length) * em, plot = { left, right: width - 16 * em, top: 8 * em, bottom: height - 24 * em };
  const xTicks = ticks(xMost, Math.min(6, Math.max(2, Math.floor((plot.right - plot.left) / (50 * em)))));
  const x = q => plot.left + q / xMost * (plot.right - plot.left), y = h => plot.bottom - h / yMost * (plot.bottom - plot.top), f = value => value.toFixed(1);

  // Only the part of a line that lies inside the plot.
  const trace = (line, from, to) => {
    if (line(from) > yMost) return null;
    let end = to;
    if (line(to) > yMost) { let low = from, high = to; for (let i = 0; i < 50; i++) { const mid = (low + high) / 2; if (line(mid) > yMost) high = mid; else low = mid; } end = low; }
    return `M${Array.from({ length: STEPS + 1 }, (_, i) => { const q = from + (end - from) * i / STEPS; return `${f(x(q))} ${f(y(Math.max(0, line(q))))}`; }).join('L')}`;
  };
  const path = (id, d, colour, more = '') => (d ? `<path data-line="${id}" fill="none" stroke="${colour}" stroke-width="${2.4 * em}" stroke-linecap="round" stroke-linejoin="round"${more} d="${d}"/>` : '');

  let svg = yTicks.map(t => `<path class="grid" d="M${f(plot.left)} ${f(y(t))}H${f(plot.right)}"/><text class="tick" x="${f(plot.left - 6 * em)}" y="${f(y(t) + 4 * em)}" text-anchor="end">${plain(t)}</text>`).join('');
  svg += xTicks.map((t, i) => `<text class="tick" x="${f(x(t))}" y="${f(plot.bottom + 17 * em)}" text-anchor="${i === xTicks.length - 1 && x(t) > plot.right - 22 * em ? 'end' : 'middle'}">${plain(t)}${i === xTicks.length - 1 ? ' L/s' : ''}</text>`).join('');

  const keys = [];
  const was = before?.result.lines && before.state.system === state.system && before.result.inputs.pumpSpeed > 0 ? before.result : null;
  if (was) {
    const end = Math.min(was.lines.pumpEnds, xMost), pump = differs(was.lines.pump, lines.pump, Math.min(end, lines.pumpEnds || end)), pipe = was.lines.pipe && (!lines.pipe || differs(was.lines.pipe, lines.pipe, xMost));
    if (pump) svg += path('beforepump', trace(was.lines.pump, 0, Math.min(end, was.lines.typedEnd)), COLOUR.before);
    if (pipe) svg += path('beforepipe', trace(was.lines.pipe, 0, xMost), COLOUR.before);
    if (pump || pipe) keys.push({ id: 'before', label: changed(state, n, before), colour: COLOUR.before });
  }
  if (lines.pipe) svg += path('pipe', trace(lines.pipe, 0, xMost), COLOUR.pipe);
  else if (lines.still < yMost) svg += `<path fill="none" stroke="${COLOUR.pipe}" stroke-width="${2.4 * em}" stroke-linecap="round" d="M${f(x(0))} ${f(y(lines.still))}V${f(plot.top)}"/>`;
  if (on) {
    const typed = Math.min(lines.typedEnd, lines.pumpEnds, xMost), last = Math.min(lines.pumpEnds, xMost);
    if (last > typed * 1.001) svg += `<path data-beyond="pump" fill="none" stroke="${COLOUR.pump}" stroke-width="${1.6 * em}" stroke-dasharray="${2 * em} ${5 * em}" stroke-linecap="round" d="${trace(lines.pump, typed, last)}"/>`;
    svg += path('pump', trace(lines.pump, 0, typed), COLOUR.pump);
  }
  keys.unshift({ id: 'pump', label: n.pumpSpeed === 100 ? 'Pump' : `Pump at ${plain(n.pumpSpeed)}%`, colour: COLOUR.pump }, { id: 'pipe', label: `${tap ? 'Needed' : 'Pipe'} ${pipeName(state.size, n)}`, colour: COLOUR.pipe });

  // The working point, or in plain words why there is none.
  const dot = (q, h, r0 = 5) => `<circle cx="${f(x(q))}" cy="${f(y(h))}" r="${r0 * em}" fill="#0F172A" stroke="#FFFFFF" stroke-width="${2 * em}"/>`;
  let under = null; // where the words cover the line that goes down to the axis
  const label = (text, q) => {
    // Too long for the chart, as with large text: on as many lines as it takes.
    const room = plot.right - plot.left - 4 * em, rows = [];
    for (const word of text.split(' ')) { const longer = rows.length ? `${rows[rows.length - 1]} ${word}` : word; if (rows.length && measure(longer) <= room) rows[rows.length - 1] = longer; else rows.push(word); }
    // Right of the point if there is room, else left of it, else at the right edge.
    const wide = Math.max(...rows.map(measure)), at = x(q), px = at + 8 * em + wide <= plot.right ? at + 8 * em : at - 8 * em - wide >= plot.left ? at - 8 * em - wide : plot.right - wide, base = i => plot.bottom - (9 + 16 * (rows.length - 1 - i)) * em;
    if (at > px - 2 * em && at < px + wide + 2 * em) under = { top: base(0) - 12 * em, bottom: base(rows.length - 1) + 3.5 * em };
    return rows.map((row, i) => `<text class="point" x="${f(px)}" y="${f(base(i))}">${row}</text>`).join('');
  };
  let summary;
  if (status === 'off') { svg += label('Pump is off', 0); summary = 'The pump is off.'; }
  else if (status === 'shut') { svg += label('Valve shut, no flow', 0) + dot(0, v.head); summary = `The valve is shut. The pump stands at ${num(v.head, 1)} m.`; }
  else if (v.beyond) { svg += label('Past the end of the pump line', 0); summary = 'The water you want is past the end of the pump line.'; }
  else if (tap) {
    const gives = lines.pump(n.demand), needs = lines.pipe(n.demand), spare = gives - needs, good = spare >= 0;
    if (needs <= yMost) svg += `<path d="M${f(x(n.demand))} ${f(y(gives))}V${f(y(needs))}" stroke="${good ? '#15803D' : '#B91C1C'}" stroke-width="${3 * em}"/>${dot(n.demand, needs, 3.5)}`;
    const gap = `${num(Math.abs(spare), 1)} m ${good ? 'to spare' : 'missing'}`; summary = `At ${plain(n.demand)} L/s: ${gap}.`;
    svg += dot(n.demand, gives) + label(gap, n.demand);
  } else if (status === 'short') { svg += label('The lines never meet', 0); summary = `The lines never meet. The pump is ${num(v.short)} m short.`; }
  else {
    // The line never runs through the words: on a decimal point it would turn 18.1 into 181.
    const words = label(`${num(v.flow)} L/s at ${num(v.head, 1)} m`, v.flow), piece = (from, to) => (to > from ? `M${f(x(v.flow))} ${f(from)}V${f(to)}` : ''), top = y(v.head) + 7 * em;
    svg += `<path d="${under ? piece(top, under.top) + piece(under.bottom, plot.bottom) : piece(top, plot.bottom)}" data-drop="" stroke="#475569" stroke-width="${1.2 * em}"/>${dot(v.flow, v.head)}${words}`;
    summary = `The lines meet at ${num(v.flow)} L/s and ${num(v.head, 1)} m.`;
  }

  const read = q => ({ pump: on && q <= lines.pumpEnds ? lines.pump(q) : null, pipe: lines.pipe ? lines.pipe(q) : null });
  const flows = [...new Set([...xTicks, ...(status === 'ok' && v.flow > 0 ? [v.flow] : [])])].sort((a, b) => a - b);
  return {
    svg, keys, summary, plot, x, y, xMost, read, flowAt: px => Math.min(xMost, Math.max(0, (px - plot.left) / (plot.right - plot.left) * xMost)),
    table: flows.map(q => { const { pump, pipe } = read(q); return [num(q), pump === null ? '\u2013' : num(pump, 1), pipe === null ? '\u2013' : num(pipe, 1)]; }),
  };
}
