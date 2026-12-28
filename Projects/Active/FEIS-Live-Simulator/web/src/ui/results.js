// What comes out: the verdict, the three tiles, the checks and the chart card.
import { num, plain } from '../engine/text.js';
import { h, fill, say, icon } from './dom.js';
import { chart } from './chart.js';

export function createVerdict({ act }) {
  let action = null;
  const mark = h('span', { class: 'mark' }), title = h('h2', { class: 'title', tabindex: '-1' }), detail = h('p', { class: 'detail' });
  const button = h('button', { type: 'button', class: 'main', hidden: true, onclick: () => action && act(action) });
  // The heading can take the focus, not the box: Android reads a box that can take the focus as one piece and drops the words inside it.
  const words = h('div', { role: 'status', 'aria-live': 'polite', 'aria-atomic': 'true', class: 'words' }, title, button, detail), el = h('section', { class: 'verdict', 'aria-label': 'Result' }, mark, words);
  return {
    el,
    show(v) {
      if (el.dataset.kind !== v.kind) { el.dataset.kind = v.kind; fill(mark, icon({ ask: 'missing' }[v.kind] ?? v.kind)); }
      say(title, v.title); say(detail, v.detail ?? '');
      action = v.action ?? null;
      if (!action && document.activeElement === button) title.focus({ preventScroll: true });
      button.hidden = !action;
      if (action) say(button, action.label);
    },
  };
}

export function createTiles({ onStep }) {
  const tiles = [0, 1, 2].map(() => {
    const value = h('b'), unit = h('span', { class: 'unit' }), label = h('span', { class: 'label' }), was = h('span', { class: 'was' });
    const el = h('button', { type: 'button', class: 'tile', onclick: () => onStep(el.dataset.step) }, h('span', { class: 'value' }, value, unit), label, was);
    return { el, value, unit, label, was };
  });
  const el = h('section', { class: 'tiles', 'aria-label': 'Main numbers' }, h('div', { class: 'row' }, tiles.map(t => t.el)), h('p', { class: 'small' }, 'Tap a number to see how it is worked out.'));
  return {
    el,
    show(now, before) {
      tiles.forEach((t, i) => {
        const n = now.tiles[i], b = before?.tiles[i];
        t.el.dataset.tile = n.id; t.el.dataset.step = n.step ?? ''; t.el.disabled = !n.step;
        say(t.value, n.value); say(t.unit, n.unit ? `\u00A0${n.unit}` : ''); // the space belongs to the unit, or a screen reader says it as one word
        say(t.label, n.label);
        say(t.was, b && b.id === n.id && b.value !== '\u2013' && b.value !== n.value ? `was ${b.value}` : '');
      });
    },
  };
}

const WORD = { within: 'Within limit', over: 'Over limit', missing: 'Not checked' };

export function createChecks({ onField }) {
  const list = h('ul'), rows = new Map(), el = h('section', { class: 'card checks', 'aria-labelledby': 'checks-title' }, h('h2', { id: 'checks-title' }, 'Checks'), list);
  const row = id => {
    const r = { mark: h('span', { class: 'mark' }), name: h('b'), have: h('span', { class: 'have' }), word: h('span', { class: 'word' }), note: h('p'), bar: h('span', { class: 'meter', 'aria-hidden': 'true' }, h('span')), field: null };
    r.button = h('button', { type: 'button', class: 'plain', onclick: () => onField(r.field) }, 'Type it');
    r.el = h('li', { 'data-check': id }, r.mark, h('div', { class: 'body' }, h('p', { class: 'top' }, r.name, r.have, r.word), r.bar, r.note), r.button);
    return r;
  };
  return {
    el,
    show(checks) {
      const wanted = checks.map(c => c.id).join();
      if (list.dataset.ids !== wanted) { rows.clear(); fill(list, checks.map(c => { rows.set(c.id, row(c.id)); return rows.get(c.id).el; })); list.dataset.ids = wanted; }
      el.hidden = !checks.length;
      for (const c of checks) {
        const r = rows.get(c.id), known = typeof c.have === 'number', limited = known && typeof c.limit === 'number' && c.limit > 0;
        if (r.el.dataset.result !== c.result) { r.el.dataset.result = c.result; fill(r.mark, icon(c.result)); }
        say(r.name, c.name); say(r.have, known ? `${num(c.have, c.places)} ${c.unit}` : ''); say(r.word, WORD[c.result]); say(r.note, c.note);
        // The tick stands at the limit, three quarters along the bar.
        r.bar.hidden = !limited; if (limited) r.bar.firstChild.style.width = `${Math.min(100, Math.max(2, c.have / c.limit * 75))}%`;
        r.field = c.result === 'missing' ? c.field : null; r.button.hidden = !r.field;
      }
    },
  };
}

export function createChartCard() {
  const SVG = 'http://www.w3.org/2000/svg', svg = document.createElementNS(SVG, 'svg');
  svg.setAttribute('role', 'img'); svg.setAttribute('tabindex', '0');
  const title = h('h2', { id: 'chart-title' }), keys = h('ul', { class: 'keys' }), reading = h('p', { class: 'reading' }), empty = h('p', { class: 'empty', hidden: true }, 'The chart comes back when every number is filled in.');
  const table = h('table', { hidden: true }), toggle = h('button', { type: 'button', class: 'plain', 'aria-expanded': 'false', onclick: () => { table.hidden = !table.hidden; toggle.setAttribute('aria-expanded', String(!table.hidden)); say(toggle, table.hidden ? 'Show as table' : 'Hide table'); } }, 'Show as table');
  const plot = h('div', { class: 'plot' }, svg, empty);
  const el = h('section', { class: 'card chart', 'aria-labelledby': 'chart-title' }, h('div', { class: 'card-head' }, title, h('span', { class: 'small' }, 'head in metres')), keys, plot, reading, table, toggle);
  let last = null, c = null, cursor = null, wide = 0, em = 1;
  const size = () => parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;

  // Letters differ from phone to phone, so the label is measured, not guessed.
  const measure = text => { svg.innerHTML = '<text class="point"></text>'; svg.firstChild.textContent = text; return Math.ceil(svg.firstChild.getComputedTextLength()) || text.length * 7 * em; };

  function draw() {
    if (!last || !wide) return;
    em = size(); const height = Math.round((wide > 460 ? 240 : 196) * Math.min(em, 1.5));
    svg.style.display = ''; c = chart({ ...last, width: wide, height, em, measure });
    svg.style.display = c ? '' : 'none'; empty.hidden = Boolean(c); keys.hidden = !c; toggle.hidden = !c; if (!c) { table.hidden = true; say(reading, ''); return; }
    svg.setAttribute('viewBox', `0 0 ${wide} ${height}`); svg.setAttribute('width', wide); svg.setAttribute('height', height);
    svg.innerHTML = `${c.svg}<path class="cursor" d=""/>`;
    svg.setAttribute('aria-label', `${title.textContent}. ${c.summary} Arrow keys read the lines.`);
    fill(keys, c.keys.map(k => { const dash = h('i'); dash.style.backgroundColor = k.colour; return h('li', { 'data-key': k.id }, dash, h('span', {}, k.label), h('b')); }));
    fill(table, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'Flow, L/s'), h('th', { scope: 'col' }, 'Pump gives, m'), h('th', { scope: 'col' }, last.state.system === 'tap' ? 'Needed, m' : 'Pipe needs, m'))), h('tbody', {}, c.table.map(row => h('tr', {}, row.map(cell => h('td', {}, cell))))));
    point();
  }

  function point() {
    if (!c) return;
    const q = cursor === null ? null : Math.min(cursor, c.xMost), read = q === null ? {} : c.read(q);
    svg.querySelector('.cursor').setAttribute('d', q === null ? '' : `M${c.x(q).toFixed(1)} ${c.plot.top}V${c.plot.bottom}`);
    for (const id of ['pump', 'pipe']) { const b = keys.querySelector(`[data-key=${id}] b`); if (b) say(b, q === null ? '' : typeof read[id] === 'number' ? `${num(read[id], 1)} m` : 'none'); }
    say(reading, q === null ? 'Touch the chart to read the lines.' : `At ${num(q)} L/s`);
  }
  const move = e => { if (!c) return; cursor = c.flowAt((e.clientX - svg.getBoundingClientRect().left) * wide / svg.clientWidth); point(); };
  svg.addEventListener('pointerdown', move); svg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons) move(e); });
  svg.addEventListener('pointerleave', () => { cursor = null; point(); });
  svg.addEventListener('blur', () => { cursor = null; point(); });
  svg.addEventListener('keydown', e => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!step || !c) return;
    e.preventDefault(); cursor = Math.min(c.xMost, Math.max(0, (cursor ?? last.result.values.flow) + step * c.xMost / 40)); point();
  });
  new ResizeObserver(() => { const now = Math.floor(plot.clientWidth); if (now !== wide || em !== size()) { wide = now; draw(); } }).observe(plot);

  return {
    el,
    show(state, result, before) {
      last = { state, result, before };
      say(title, state.system === 'tap' ? 'What the pump gives and the tap needs' : 'Where pump and pipe agree');
      draw();
    },
  };
}

// Results of the worked steps, shared by the sheet and the report.
export const stepNode = s => h('section', { class: 'step', id: `step-${s.id}` },
  h('h3', { tabindex: '-1' }, s.name, h('span', { class: 'sr' }, ': '), h('b', {}, s.answer)), h('p', { class: 'formula' }, s.formula), s.numbers && h('p', { class: 'numbers' }, `${s.numbers} = ${s.answer}`), s.note && h('p', { class: 'note' }, s.note),
  h('p', { class: 'source' }, `${s.source}. Checked by an engineer: no.`));
export const typedValue = v => (typeof v === 'number' ? plain(v) : String(v ?? ''));
