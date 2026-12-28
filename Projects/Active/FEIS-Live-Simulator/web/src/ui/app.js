// Wires the screen together. One state, solved once per frame, shown by everything at the same time.
import { SYSTEMS, sample, change, solve, autoSize, samplesIn } from '../engine/model.js';
import { steps } from '../engine/steps.js';
import { h, fill, say, icon, onPhone } from './dom.js';
import { createStore } from './store.js';
import { createStage } from './stage.js';
import { createDock, createFields } from './controls.js';
import { createVerdict, createTiles, createChecks, createChartCard, stepNode } from './results.js';
import { createSheets, createToast } from './sheets.js';
import { reportData, reportNode, reportText, dateText, VERSION, DISCLAIMER, NOT_INCLUDED } from './report.js';
import { words } from './words.js';

const box = (() => { try { return window.localStorage; } catch { return undefined; } })();
const remember = { get(key) { try { return box.getItem(`feis-sim:${key}`); } catch { return null; } }, set(key, value) { try { box.setItem(`feis-sim:${key}`, value); } catch { /* only a comfort setting */ } } };
const native = window.FEISNative, page = document.documentElement, $ = id => document.getElementById(id);

// The phone's own text size. Every length on the page follows it, so boxes grow together with their words.
function textSize(scale) { page.style.fontSize = scale > 0 && scale !== 1 ? `${Math.min(2, Math.max(0.85, scale)) * 100}%` : ''; }
textSize(native?.fontScale?.());

const store = createStore(box), opened = store.recall();
let state = opened.state, result = solve(state), solved = state, before = null, gesture = null, frame = 0, saving = 0, told = false, workName = '';

// Everything one gesture changes counts as one change, so "before" is what stood there when the finger came down.
function set(changes, from) {
  const next = change(state, changes), same = Object.keys(changes).every(k => (k === 'size' ? state.size === next.size : state.values[k] === next.values[k] && state.own.includes(k)));
  if (same) return;
  const moved = Object.keys(changes).some(k => k === 'size' || state.values[k] !== next.values[k]);
  if (moved && (from === undefined || from !== gesture)) before = { state, result: solved === state ? result : solve(state) };
  gesture = from; state = next; soon();
}
const end = () => { gesture = null; };
const soon = () => { if (!frame) frame = requestAnimationFrame(refresh); };

function samplesLeft() {
  const { asked, left } = samplesIn(state);
  return !left.length ? '' : left.length === asked.length ? 'all' : 'some';
}

function refresh() {
  frame = 0; result = solve(state); solved = state;
  const now = words(state, result);
  verdict.show(result.verdict); say(mini.lastChild, result.verdict.title); if (mini.dataset.kind !== result.verdict.kind) { mini.dataset.kind = result.verdict.kind; mini.firstChild.replaceWith(icon({ ask: 'missing' }[result.verdict.kind] ?? result.verdict.kind)); }
  stage.show(state, result, now, samplesLeft()); dock.show(state, result);
  tiles.show(now, before && words(before.state, before.result)); chartCard.show(state, result, before); checks.show(result.checks); fields.show(state, result);
  for (const b of tabs) b.setAttribute('aria-current', String(b.dataset.system === state.system));
  document.title = `${SYSTEMS[state.system].name} | FEIS Live Simulator`;
  clearTimeout(saving); saving = setTimeout(keep, 250);
}

function keep() {
  clearTimeout(saving); saving = 0;
  const done = store.keep(state); unsaved.hidden = done.ok; say(unsaved, done.message ?? '');
  if (!done.ok && !told) { told = true; toast.show(done.message); }
}

function go(system) {
  if (system === state.system) return;
  if (saving) keep();
  state = store.recall(system).state; before = null; workName = ''; end(); refresh();
}

const goTo = field => { if (!dock.focus(field)) fields.focus(field); };
function act(action) { if (action.set) { set(action.set); end(); } else goTo(action.field); }
function auto() {
  const fit = autoSize(state);
  if (!fit.size) { toast.show([fit.title, fit.detail].filter(Boolean).join(' '), fit.field && { label: 'Type it', run: () => goTo(fit.field) }); return; }
  const same = fit.size === state.size; set({ size: fit.size }); end();
  const over = solve(state).checks.filter(c => c.result === 'over').map(c => c.name.toLowerCase()); // a pipe size cannot repair everything
  toast.show(`DN${fit.size} is ${same ? 'already ' : ''}the smallest size ${over.length ? `for your other limits. Still over its limit: ${over.join(', ')}.` : 'that fits.'}`);
}

const sheets = createSheets(), toast = createToast();
const verdict = createVerdict({ act }), stage = createStage({ onStep: showSteps, onField: goTo, remember, updateHint: native ? 'Updating \u201cAndroid System WebView\u201d in the Play Store may help.' : 'Updating your browser may help.' }), dock = createDock({ set, end, auto }), tiles = createTiles({ onStep: showSteps });
const chartCard = createChartCard(), checks = createChecks({ onField: goTo }), fields = createFields({ set, end }), unsaved = h('p', { class: 'unsaved', role: 'alert', hidden: true });
const mini = h('button', { type: 'button', class: 'mini', hidden: true, 'aria-hidden': 'true', tabindex: '-1', onclick: () => window.scrollTo({ top: 0, behavior: 'smooth' }) }, h('span'), h('b'));
const tabs = [...document.querySelectorAll('[data-system]')];

function ready() { // steps and reports need a result
  if (frame) { cancelAnimationFrame(frame); refresh(); }
  if (result.values) return true;
  toast.show('Fill in the missing numbers first.'); if (result.verdict.action?.field) goTo(result.verdict.action.field);
  return false;
}

function showSteps(at) {
  if (!ready()) return;
  const list = steps(state, result), intro = h('p', { class: 'small' }, 'Each line shows the formula, your numbers in it, and where it comes from.');
  const { dialog } = sheets.show('How it is worked out', list.length ? [intro, list.map(stepNode)] : h('p', {}, 'The pump is off, so there is nothing to work out.'));
  const target = at && dialog.querySelector(`#step-${at}`);
  if (target) { target.classList.add('here'); target.querySelector('h3').focus({ preventScroll: true }); target.scrollIntoView({ block: 'start' }); }
}

function currentReport() { return reportData({ state, result, steps: steps(state, result), drawn: stage.drawn, name: workName, when: new Date() }); }

async function share(text, title) {
  if (native?.share) { native.share(text); return; }
  try {
    if (navigator.share) await navigator.share({ title, text });
    else { await navigator.clipboard.writeText(text); shared('Copied. Paste it into a message.'); }
  } catch (error) { if (error?.name !== 'AbortError') shared('Sharing did not work here. Use Print or PDF.'); }
}
let shared = text => toast.show(text);

function showReport() {
  if (!ready()) return;
  const data = currentReport(), said = h('p', { class: 'small', role: 'status' });
  shared = text => say(said, text);
  sheets.show('Report', [reportNode(data, stage.drawing(330, 330)), said], { foot: [
    h('button', { type: 'button', class: 'main', onclick: () => { fill($('paper'), reportNode(data, stage.drawing(420, 420))); if (native?.print) native.print(data.title); else window.print(); } }, icon('print'), 'Print or PDF'),
    h('button', { type: 'button', class: 'second', onclick: () => share(reportText(data), data.title) }, icon('share'), 'Share as text'),
  ] });
}

function showWork() {
  const list = h('ul', { class: 'work' }), said = h('p', { class: 'error', role: 'alert' }), swapped = h('p', { class: 'small replaced', role: 'status' }), name = h('input', { id: 'work-name', type: 'text', maxlength: '60', autocomplete: 'off', placeholder: 'For example: House in Liloan', value: workName });
  const sheet = sheets.show('Saved work', [
    h('form', { class: 'save', onsubmit: e => { e.preventDefault(); const done = store.save(name.value, state); say(said, done.ok ? '' : done.message); fill(swapped); if (done.ok) { workName = done.name; draw(); if (done.replaced) swap(done.replaced); } else name.focus(); } }, h('label', { for: 'work-name' }, 'Name of this work'), h('div', { class: 'row' }, name, h('button', { type: 'submit', class: 'main' }, 'Save')), said, swapped),
    list, h('p', { class: 'small' }, 'Saved on this phone only. Nothing is sent. If you remove the app, saved work goes with it.')]);
  const trouble = store.trouble(); if (trouble) say(said, trouble);
  function swap(old) {
    fill(swapped, `Saved. It replaced the older \u201c${old.name}\u201d (${SYSTEMS[old.state.system].name}).`, h('button', { type: 'button', class: 'plain', onclick: () => { store.restore(old); workName = ''; fill(swapped, 'The older one is back. The numbers on the screen are not saved under a name.'); draw(); } }, 'Undo'));
  }
  function draw() {
    const all = store.list();
    fill(list, all.length ? all.map(w => row(w)) : h('li', { class: 'none' }, 'Nothing saved yet. Give this work a name and press Save.'));
  }
  function row(w) {
    const el = h('li', {}, h('button', { type: 'button', class: 'open', onclick: () => open(w) }, h('b', {}, w.name), h('span', {}, `${SYSTEMS[w.system].name}, ${dateText(new Date(w.at))}`)), h('button', { type: 'button', class: 'round', 'aria-label': `Delete ${w.name}`, onclick: () => {
      const gone = store.remove(w.id); if (!gone) return;
      fill(el, h('span', { class: 'gone' }, `Deleted ${w.name}`), h('button', { type: 'button', class: 'plain', onclick: () => { store.restore(gone); draw(); } }, 'Undo')); el.lastChild.focus();
    } }, icon('bin')));
    return el;
  }
  function open(w) {
    const found = store.open(w.id); if (!found) { say(said, 'This work could not be read.'); return; }
    if (saving) keep();
    const was = { state, workName }, there = store.recall(w.system).state; // what stood on the screen, and in the system of the opened work
    state = found.state; before = null; workName = w.name; end(); sheet.close(); refresh();
    toast.show(found.message ?? `Opened ${w.name}.`, { label: 'Undo', run: () => { store.keep(there); ({ state, workName } = was); before = null; end(); refresh(); } });
  }
  draw();
}

function startAgain() {
  const old = { state, workName }; state = sample(state.system); before = null; workName = ''; end(); refresh();
  toast.show('Back to the sample numbers.', { label: 'Undo', run: () => { ({ state, workName } = old); before = null; refresh(); } });
}

function showAbout() {
  sheets.show('About this simulator', [
    h('p', {}, 'Change a pipe, a pump or a valve and see what the water does. Every number on the screen comes from the same calculation.'),
    h('p', { class: 'strong' }, DISCLAIMER), h('p', {}, NOT_INCLUDED),
    h('h3', {}, 'Where the formulas come from'), h('p', {}, 'The FEIS formula library, and the public manual of EPANET 2.2 for fittings and pump lines. No engineer has checked this version yet. Pipe sizes are Schedule 40 steel; type the inside diameter for any other pipe.'),
    h('h3', {}, 'Your data'), h('p', {}, 'It works without internet. Your numbers stay on this phone. There is no account and no tracking.'), native?.checkForUpdate && h('p', {}, 'About once an hour, while it is open, the app asks GitHub if there is a newer version. Your numbers are never sent.'),
    h('h3', {}, '3D drawing'), h('p', {}, 'three.js, copyright its authors, used under the MIT licence. The licence text comes with the app.'), h('p', {}, h('button', { type: 'button', class: 'plain', onclick: showLicence }, 'Read the licence')),
    h('p', { class: 'small' }, `Version ${VERSION}`)]);
}

async function showLicence() {
  const text = await fetch('vendor/three/LICENSE').then(r => r.text()).catch(() => 'The licence file could not be opened. It is in the app under vendor/three/LICENSE.');
  sheets.show('Licence of three.js', h('pre', { class: 'licence' }, text));
}

function showMenu() {
  const item = (name, text, run) => h('li', {}, h('button', { type: 'button', onclick: () => { menu.close(); run(); } }, icon(name), text));
  const on = stage.three === 'on', menu = sheets.show('Menu', h('ul', { class: 'menu' }, item('steps', 'Worked steps', () => showSteps()), item('report', 'Report', showReport), item('folder', 'Saved work', showWork),
    item('home', on ? 'Use the flat drawing' : 'Use the 3D building', () => { stage.use3d(!on); }), item('again', 'Start again with the sample', startAgain), native?.checkForUpdate && item('info', 'Look for an update', () => native.checkForUpdate()), item('info', 'About this simulator', showAbout)), { small: true });
}

fill($('app'), h('div', { class: 'first' }, verdict.el, stage.el, stage.notes, dock.el), h('div', { class: 'rest' }, unsaved, tiles.el, chartCard.el, checks.el, fields.el,
  h('section', { class: 'actions', 'aria-label': 'More' }, h('button', { type: 'button', class: 'second', onclick: () => showSteps() }, icon('steps'), 'Worked steps'), h('button', { type: 'button', class: 'second', onclick: showReport }, icon('report'), 'Report'), h('button', { type: 'button', class: 'second', onclick: showWork }, icon('folder'), 'Saved work'))));
document.body.append(mini, toast.el);
const wide = matchMedia('(min-width: 900px)'), seat = () => (wide.matches ? checks.el.before(stage.tips) : stage.notes.prepend(stage.tips)); // warnings stay in sight: beside the checks on a computer, under the building on a phone
wide.addEventListener('change', seat); seat();
for (const b of tabs) b.addEventListener('click', () => go(b.dataset.system));
$('menu').append(icon('menu')); $('menu').addEventListener('click', showMenu);

// The controls stay under the thumb unless large text or a low screen would let them cover too much.
let tallest = 0, across = 0;
function fit() {
  if (!innerWidth || !innerHeight) return; // an app window that is still opening has no size yet
  if (innerWidth !== across) { across = innerWidth; tallest = 0; }
  tallest = Math.max(tallest, innerHeight); // an open keyboard must not move the controls
  const top = document.querySelector('.head'), nav = top.querySelector('nav'), mark = top.querySelector('img');
  top.classList.toggle('wrapped', nav.offsetTop >= mark.offsetTop + mark.offsetHeight);
  document.body.classList.remove('dock-flow'); // always measured in the normal layout, or it could never switch back
  const tall = dock.el.offsetHeight, rem = parseFloat(getComputedStyle(page).fontSize); document.body.classList.toggle('dock-flow', innerWidth < 18 * rem || tall > tallest * 0.45);
  page.style.setProperty('--head', `${top.offsetHeight}px`); page.style.setProperty('--dock', `${tall}px`); page.style.setProperty('--full', `${tallest}px`);
}
document.addEventListener('focusin', e => document.body.classList.toggle('typing', onPhone && Boolean(e.target.closest('.fields .box, dialog input'))));
document.addEventListener('focusout', () => document.body.classList.remove('typing'));
new ResizeObserver(fit).observe(dock.el); window.addEventListener('resize', fit);
new IntersectionObserver(entries => { mini.hidden = entries[entries.length - 1].isIntersecting; }, { rootMargin: '-8px 0px 0px 0px' }).observe(verdict.el);
document.addEventListener('visibilitychange', () => { if (document.hidden) keep(); }); window.addEventListener('pagehide', keep);

refresh(); fit(); document.body.classList.add('ready');
if (opened.message) toast.show(opened.message);
if (native?.flatOnly?.()) { stage.stayFlat(); toast.show('The 3D drawing stopped, so this is the flat drawing. You can switch 3D back on in the menu.'); } else requestAnimationFrame(() => setTimeout(() => stage.start3d(), 30));

// For the phone's back button and text size, and for the tests.
window.SIM = { back: () => sheets.back(), text: textSize, version: VERSION, stage, get state() { return state; }, get result() { return result; } };
native?.ready?.(); // the last line on purpose: a new version that cannot get this far is taken back
