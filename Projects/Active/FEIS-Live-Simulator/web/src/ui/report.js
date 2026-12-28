// The report: what was typed, what came out, and how. For study, not for approval.
import { FIELDS, SYSTEMS, SETTINGS } from '../engine/model.js';
import { num, plain } from '../engine/text.js';
import { h } from './dom.js';
import { stepNode } from './results.js';

export const VERSION = '0.1.0';
export const DISCLAIMER = 'For study and first sizing. This is not a signed design and not an approval. A licensed engineer or master plumber checks it and decides.';
export const NOT_INCLUDED = 'Not included: pressure surge (water hammer), noise, pipe strength and supports, water quality, and the electrical supply.';
const WORD = { within: 'Within limit', over: 'Over limit', missing: 'Not checked' };
const MAIN = ['flow', 'speed', 'head', 'short', 'lowest', 'left', 'pressure', 'carried', 'needed', 'power', 'cost', 'fill', 'suction'];
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const two = n => String(n).padStart(2, '0');

export const dateText = d => `${d.getDate()} ${MONTHS[d.getMonth()]} ${d.getFullYear()}, ${two(d.getHours())}:${two(d.getMinutes())}`;

export function reportData({ state, result, steps, drawn, name, when }) {
  const { system, size, own } = state, { groups, main, name: title, about } = SYSTEMS[system];
  const row = id => {
    const f = FIELDS[id], value = result.inputs[id], fromSize = id === 'bore' && size;
    return { label: f.label, value: value === null ? 'not typed' : `${plain(value)}${f.unit ? ` ${f.unit}` : ''}`, from: value === null ? '' : fromSize ? `DN${size}` : own.includes(id) ? 'yours' : 'sample' };
  };
  const inputs = [{ title: 'Set on the screen', rows: [{ label: 'Pipe size', value: size ? `DN${size}` : 'your own', from: '' }, ...main.filter(id => id !== 'size').map(id => (SETTINGS.includes(id) ? { ...row(id), from: '' } : row(id)))] }, ...groups.map(g => ({ title: g.title, rows: g.fields.filter(id => !main.includes(id)).map(id => (SETTINGS.includes(id) ? { ...row(id), from: '' } : row(id))) }))];
  return {
    title: `Water study: ${title.toLowerCase()}`, name: name ?? '', about, when: dateText(when), verdict: result.verdict, notes: result.notes, drawn,
    results: MAIN.map(id => steps.find(s => s.id === id)).filter(Boolean).map(s => ({ label: s.name, value: s.answer })),
    checks: result.checks.map(c => ({ name: c.name, word: WORD[c.result], result: c.result, have: typeof c.have === 'number' ? `${num(c.have, c.places)} ${c.unit}` : '\u2013', note: c.note })),
    inputs, steps, samples: inputs.reduce((sum, g) => sum + g.rows.filter(r => r.from === 'sample').length, 0),
  };
}

const sampleLine = d => (d.samples === 1 ? '1 of the numbers below is a made-up sample. It is marked.' : d.samples ? `${d.samples} of the numbers below are made-up samples. They are marked.` : 'Pipe size, pump speed and valve are as set on the screen. No other number is a sample.');

export function reportText(d) {
  const lines = [`FEIS Live Simulator`, `${d.title}${d.name ? ` (${d.name})` : ''}`, d.when, '', `RESULT: ${d.verdict.title}`, d.verdict.detail ?? '', '', ...d.results.map(r => `${r.label}: ${r.value}`), '', 'CHECKS', ...d.checks.map(c => `${c.name}: ${c.word}. ${c.note}`), ...(d.notes.length ? ['', 'PLEASE NOTE', ...d.notes] : []), '', 'NUMBERS USED', sampleLine(d)];
  for (const g of d.inputs) lines.push(`${g.title}: ${g.rows.map(r => `${r.label} ${r.value}${r.from ? ` (${r.from})` : ''}`).join('; ')}`);
  lines.push('', NOT_INCLUDED, DISCLAIMER, `Version ${VERSION}. Not yet checked by an engineer.`);
  return lines.join('\n');
}

export function reportNode(d, drawing) {
  const picture = h('div', { class: 'picture', role: 'img', 'aria-label': 'Drawing of the building, not to scale for pipes, pump and valves' }); picture.innerHTML = drawing;
  const table = (rows, more = {}) => h('table', more, h('tbody', {}, rows));
  return h('article', { class: 'report' },
    h('header', {}, h('p', { class: 'brand' }, 'FEIS Live Simulator'), h('h2', {}, d.title), d.name && h('p', {}, d.name), h('p', { class: 'small' }, `${d.about} ${d.when}`)),
    h('div', { class: 'result', 'data-kind': d.verdict.kind }, h('b', {}, d.verdict.title), h('p', {}, d.verdict.detail)),
    h('div', { class: 'pair' }, picture, table(d.results.map(r => h('tr', {}, h('th', { scope: 'row' }, r.label), h('td', {}, r.value))))),
    h('h3', {}, 'Checks'), table(d.checks.map(c => h('tr', {}, h('th', { scope: 'row' }, c.name), h('td', { 'data-result': c.result }, c.word), h('td', {}, c.have), h('td', {}, c.note))), { class: 'wide' }),
    h('h3', {}, 'Numbers used'), h('p', { class: d.samples ? 'warn' : 'small' }, sampleLine(d)),
    d.inputs.map(g => h('section', {}, h('h4', {}, g.title), table(g.rows.map(r => h('tr', { 'data-from': r.from }, h('th', { scope: 'row' }, r.label), h('td', {}, r.value), h('td', { class: 'from' }, r.from)))))),
    h('h3', {}, 'How each number was worked out'), d.steps.map(s => { const n = stepNode(s); n.removeAttribute('id'); n.querySelector('h3').removeAttribute('tabindex'); return n; }),
    h('h3', {}, 'Please note'), d.notes.map(text => h('p', { class: 'strong' }, text)), h('p', {}, d.drawn), h('p', {}, NOT_INCLUDED), h('p', { class: 'strong' }, DISCLAIMER), h('p', { class: 'small' }, `Version ${VERSION}. The formulas have not yet been checked by an engineer.`));
}
