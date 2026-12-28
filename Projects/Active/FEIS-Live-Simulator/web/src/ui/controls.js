// Everything the user can set: three controls under the thumb, and the rest in groups.
import { FIELDS, SIZES, SYSTEMS, readNumber } from '../engine/model.js';
import { plain } from '../engine/text.js';
import { h, fill, say, icon } from './dom.js';

const shown = value => (typeof value === 'number' ? plain(value) : value);
const touch = matchMedia('(pointer: coarse)');
const clamp = (v, low, high) => Math.min(high, Math.max(low, v));

// A box for a typed number. It answers shortly after the typing stops, and at once on Enter or when left.
// Only then is the text tidied ("13 m" becomes 13), so nothing changes under the typing finger.
function typed(id, inputId, { set, end }) {
  const f = FIELDS[id], input = h('input', { id: inputId, type: 'text', inputmode: f.min < 0 ? 'text' : 'decimal', enterkeyhint: 'done', autocomplete: 'off', maxlength: '24', placeholder: f.optional ? 'not typed' : '' });
  let timer = 0;
  const commit = tidy => { clearTimeout(timer); timer = 0; const text = input.value.trim(), value = readNumber(text, f.unit).value ?? text; set({ [id]: value }, inputId); if (tidy) input.value = shown(value); };
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(commit, 600, false); });
  input.addEventListener('change', () => commit(true));
  input.addEventListener('focus', () => input.select());
  input.addEventListener('blur', () => { if (timer) commit(true); end(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter') { commit(true); if (touch.matches) input.blur(); else input.select(); } // on a phone, "done" closes the keyboard
    const way = { ArrowUp: 1, ArrowDown: -1 }[e.key], now = readNumber(input.value, f.unit).value;
    if (way && now !== undefined) { e.preventDefault(); input.value = plain(clamp(Number((now + way * f.step).toFixed(6)), f.min, f.max)); commit(true); }
  });
  return { input, box: h('span', { class: 'box' }, input, f.unit && h('span', { class: 'unit', 'aria-hidden': 'true' }, f.unit)), show(value) { if (document.activeElement !== input && input.value !== shown(value)) input.value = shown(value); } };
}

function slider(id, act) {
  const f = FIELDS[id], most = f.slide ?? f.max, name = f.label.toLowerCase();
  const range = h('input', { id: `${id}-slide`, type: 'range', min: f.min, max: most, step: f.step }), box = typed(id, id, act);
  box.input.setAttribute('aria-label', `${f.label}${f.unit ? `, ${f.unit}` : ''}, type it`);
  range.addEventListener('input', () => act.set({ [id]: Number(range.value) }, range.id));
  range.addEventListener('change', act.end);
  let value = Number(range.value);
  const nudge = way => { act.set({ [id]: clamp(Number((value + way * f.step).toFixed(6)), f.min, f.max) }, `${id}-nudge`); };
  const button = (way, label, sign) => {
    let wait = 0, held = false;
    const stop = () => { clearTimeout(wait); clearInterval(wait); wait = 0; };
    const b = h('button', { type: 'button', class: 'nudge', 'aria-label': `${label} ${name}` }, icon(sign));
    b.addEventListener('pointerdown', () => { held = false; wait = setTimeout(() => { held = true; wait = setInterval(() => nudge(way), 70); }, 420); });
    for (const type of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(type, () => { stop(); if (held) act.end(); });
    b.addEventListener('click', () => { if (!held) { nudge(way); act.end(); } held = false; });
    return b;
  };
  const less = button(-1, 'Less', 'minus'), more = button(1, 'More', 'plus');
  return {
    id, box, range, el: h('div', { class: 'slide', 'data-control': id }, less, h('div', { class: 'track' }, h('label', { for: range.id }, f.label), range), more, box.box),
    show(state, problems) {
      const read = readNumber(state.values[id], f.unit), wrong = problems.some(p => p.field === id);
      if (read.value !== undefined) { value = clamp(read.value, f.min, f.max); if (Number(range.value) !== value) range.value = value; }
      range.style.setProperty('--fill', `${clamp((value - f.min) / (most - f.min), 0, 1) * 100}%`); range.setAttribute('aria-valuetext', `${plain(value)} ${f.unit}`);
      box.show(state.values[id]); box.input.setAttribute('aria-invalid', String(wrong)); less.disabled = value <= f.min; more.disabled = value >= f.max;
    },
  };
}

export function createDock(act) {
  const el = h('section', { class: 'dock', 'aria-label': 'Controls' });
  let system = null, sliders = [], sizes = [], legend = null;
  function build(id) {
    system = id;
    sizes = SIZES.map(({ dn }) => h('input', { type: 'radio', name: 'size', value: dn, onchange: () => { act.set({ size: dn }, `size-${dn}`); act.end(); } }));
    legend = h('span'); sliders = SYSTEMS[id].main.filter(m => m !== 'size').map(m => slider(m, act));
    fill(el, h('fieldset', { class: 'sizes' }, h('legend', {}, legend), h('div', { class: 'row' }, h('div', { class: 'segments' }, sizes.map((input, i) => h('label', {}, input, h('span', {}, h('span', { class: 'sr' }, 'DN '), String(SIZES[i].dn))))), h('button', { type: 'button', class: 'auto', onclick: act.auto, 'aria-label': 'Pick the smallest pipe size within the limits' }, 'Auto'))), sliders.map(s => s.el));
  }
  return {
    el,
    show(state, r) {
      if (system !== state.system) build(state.system);
      for (const input of sizes) input.checked = Number(input.value) === state.size;
      say(legend, state.size ? 'Pipe size, DN' : `Pipe size: your own, ${shown(state.values.bore)} mm inside`);
      for (const s of sliders) s.show(state, r.problems);
    },
    focus(id) { const s = sliders.find(x => x.id === id); if (!s) return false; s.box.input.focus(); return true; },
  };
}

export function createFields(act) {
  const holder = h('div'), el = h('section', { class: 'card fields', 'aria-labelledby': 'fields-title' }, h('h2', { id: 'fields-title' }, 'All numbers'), h('p', { class: 'small' }, 'Start with your own building and pump. What still says \u201csample\u201d is made up.'), holder);
  let system = null, groups = [];
  function build(id) {
    system = id;
    groups = SYSTEMS[id].groups.map(g => {
      const fields = g.fields.map(field => {
        const f = FIELDS[field], inputId = `in-${field}`, t = typed(field, inputId, act), tag = h('span', { class: 'tag' }), error = h('p', { class: 'error', id: `error-${field}` });
        t.input.setAttribute('aria-describedby', `error-${field} help-${field}`);
        return { id: field, ...t, tag, error, row: h('div', { class: 'field', 'data-field': field }, h('div', { class: 'words' }, h('p', { class: 'name' }, h('label', { for: inputId }, f.label), tag), error, h('p', { class: 'help', id: `help-${field}` }, f.help)), t.box) };
      });
      const count = h('span', { class: 'count' });
      return { fields, count, el: h('details', {}, h('summary', {}, h('span', {}, g.title), count, icon('go')), fields.map(x => x.row)) };
    });
    fill(holder, groups.map(g => g.el));
  }
  return {
    el,
    show(state, r) {
      if (system !== state.system) build(state.system);
      for (const g of groups) {
        let samples = 0, wrong = 0;
        for (const x of g.fields) {
          const value = state.values[x.id], problem = r.problems.find(p => p.field === x.id), own = state.own.includes(x.id) || (x.id === 'bore' && state.size), kind = problem ? 'fix' : value === '' ? 'empty' : own ? 'yours' : 'sample';
          x.show(value); x.input.setAttribute('aria-invalid', String(Boolean(problem))); say(x.error, problem?.message ?? ''); x.error.hidden = !problem;
          if (x.tag.dataset.kind !== kind) { x.tag.dataset.kind = kind; say(x.tag, kind === 'fix' ? 'to fix' : x.id === 'bore' && kind === 'yours' && state.size ? `DN${state.size}` : kind); } else if (x.id === 'bore' && kind === 'yours') say(x.tag, state.size ? `DN${state.size}` : 'yours');
          if (kind === 'sample') samples++; if (problem) wrong++;
        }
        say(g.count, wrong ? `${wrong} to fix` : samples ? `${samples} ${samples === 1 ? 'sample' : 'samples'}` : 'all yours'); g.count.dataset.kind = wrong ? 'fix' : samples ? 'sample' : 'yours';
      }
    },
    focus(id) {
      const g = groups.find(x => x.fields.some(f => f.id === id)); if (!g) return false;
      g.el.open = true; const { input, row } = g.fields.find(f => f.id === id);
      input.focus({ preventScroll: true }); row.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      return true;
    },
  };
}
