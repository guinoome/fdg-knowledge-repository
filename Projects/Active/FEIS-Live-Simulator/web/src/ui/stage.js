// The building with its labels. The flat drawing shows first; the 3D one takes over when it is ready.
import { sample, solve } from '../engine/model.js';
import { layout } from '../view/layout.js';
import { lookOf, legendGradient } from '../view/look.js';
import { drawFlat, projector } from '../view/flat.js';
import { plain } from '../engine/text.js';
import { h, say, fill, icon } from './dom.js';

const SVG = 'http://www.w3.org/2000/svg';
const clamp = (v, low, high) => Math.min(high, Math.max(low, v));

// The points in the building that the three labels and the height label belong to.
function spotsOf(l) {
  const end = l.route[l.route.length - 1], box = l.roofTank ?? l.coil, first = box ? [box.x1, box.y0, (box.z0 + box.z1) / 2] : end;
  let riser = [l.route[0], l.route[1]];
  for (let i = 1; i < l.route.length; i++) if (l.route[i][2] - l.route[i - 1][2] > riser[1][2] - riser[0][2]) riser = [l.route[i - 1], l.route[i]];
  const middle = riser[0].map((v, i) => v + (riser[1][i] - v) * 0.42);
  return { labels: [first, middle, l.pump], rise: [l.dimension.at[0], l.dimension.at[1], (l.dimension.from + l.dimension.to) / 2] };
}

export function createStage({ onStep, onField, remember, updateHint }) {
  let l = null, look = null, view = null, flatPoint = null, spots = null, scene = null, wanted = remember.get('3d') !== 'off', failed = false, onChange = () => {};
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches, boxes = [], stacked = false, spoken = '', tooSlow = false, whyFlat = '';
  const still = paused;

  const flat = h('div', { class: 'flat', role: 'img' }), leads = document.createElementNS(SVG, 'svg'); leads.setAttribute('class', 'leads'); leads.setAttribute('aria-hidden', 'true');
  const lines = [0, 1, 2].map(() => { const g = ['path', 'circle'].map(t => leads.appendChild(document.createElementNS(SVG, t))); g[1].setAttribute('r', '2.600'); return g; });
  let canvas = makeCanvas();
  const callouts = [0, 1, 2].map(i => {
    const mark = h('span', { class: 'mark' }), title = h('b'), text = h('span', { class: 'text' }), el = h('button', { type: 'button', class: 'callout', 'data-callout': i, onclick: () => onStep(el.dataset.step) }, h('span', { class: 'top' }, mark, title), text);
    return { el, mark, title, text };
  });
  const riseValue = h('b'), riseLabel = h('span'), rise = h('button', { type: 'button', class: 'rise', onclick: () => onField(rise.dataset.field) }, riseValue, riseLabel);
  const pause = h('button', { type: 'button', class: 'round', hidden: true, onclick: () => setPaused(!paused, true) }), home = h('button', { type: 'button', class: 'round', 'aria-label': 'Turn the building back', hidden: true, onclick: () => scene?.home() }, icon('home'));
  const chip = h('p', { class: 'chip' }), most = h('span'), scale = h('span', { class: 'scale' }); scale.style.backgroundImage = legendGradient;
  const key = h('span', { class: 'key', role: 'img' }, h('span', {}, 'Water speed'), scale, h('span', { class: 'ends' }, h('span', {}, '0'), most));
  const hint = h('p', { class: 'hint', hidden: true, 'aria-hidden': 'true' }, icon('turn'), 'Drag to turn');
  const frame = h('div', { class: 'view' }, flat, canvas, leads, h('div', { class: 'buttons' }, pause, home), rise, h('div', { class: 'legend' }, chip, key), hint);
  const tips = h('div', { class: 'tips' }), remarks = h('p', { class: 'small' }), notes = h('div', { class: 'notes' }, tips, remarks), el = h('section', { class: 'stage', 'aria-label': 'Building' }, frame, h('div', { class: 'callouts' }, callouts.map(c => c.el)));

  function makeCanvas() {
    const c = h('canvas', { class: 'solid', tabindex: '0', role: 'img', hidden: true });
    c.addEventListener('keydown', e => {
      const act = { ArrowLeft: () => scene.turn(-0.26), ArrowRight: () => scene.turn(0.26), ArrowUp: () => scene.turn(0, 0.12), ArrowDown: () => scene.turn(0, -0.12), '+': () => scene.zoom(1.25), '=': () => scene.zoom(1.25), '-': () => scene.zoom(0.8), Home: () => scene.home(), ' ': () => setPaused(!paused, true) }[e.key];
      if (act && scene) { e.preventDefault(); act(); }
    });
    c.addEventListener('dblclick', () => scene?.home());
    c.addEventListener('pointermove', e => { if (e.buttons && !hint.hidden) { hint.hidden = true; remember.set('turned', 'yes'); } });
    return c;
  }

  function setPaused(value, asked = false) {
    paused = value; if (!value) tooSlow = false; scene?.pause(value, asked); remark();
    fill(pause, icon(value ? 'play' : 'pause')); pause.setAttribute('aria-label', value ? 'Let the water move' : 'Stop the movement');
  }

  const drawn = () => ['Pipes, pump, valve and tanks are drawn larger than life.', ...(l ? l.notes : [])].join(' ');
  // About the drawing itself: what is not to scale, and why it stands still or is flat.
  function remark() {
    say(remarks, [drawn(), tooSlow && 'This phone draws slowly, so the water stands still. Press play to let it move.',
      whyFlat === 'start' && `This is the flat drawing, because the 3D one could not start here. ${updateHint}`, whyFlat === 'stopped' && 'The 3D drawing stopped, so this is the flat drawing. You can switch 3D back on in the menu.'].filter(Boolean).join(' '));
  }

  // Labels keep their place while the building turns; only the thin lines follow it.
  function arrange() {
    if (!l) return;
    const width = frame.clientWidth, height = frame.clientHeight; if (!width || !height) return;
    const em = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
    el.classList.remove('stacked'); // always measured in the normal layout, or it could never switch back
    el.classList.toggle('stacked', stacked = callouts[0].el.offsetWidth > width * 0.4 || height < 210 * em);
    const wide = width >= 560 * em, w = stacked ? 0 : callouts[0].el.offsetWidth, sizes = callouts.map(c => c.el.offsetHeight);
    const inset = stacked ? { left: 56 * em, right: 14, top: 12, bottom: 20 } : { left: wide ? 60 : 34 * em, right: wide ? w + 30 : Math.round(w * 0.32), top: 12, bottom: wide ? 26 : 24 };
    const changed = !view || view.width !== width || view.height !== height || view.inset.right !== inset.right || view.inset.left !== inset.left;
    view = { width, height, inset }; flatPoint = projector(l, view); spots = spotsOf(l);
    leads.setAttribute('viewBox', `0 0 ${width} ${height}`);
    if (!stacked) {
      const gap = 8, x = width - w - 8, tops = spots.labels.map((p, i) => flatPoint(p)[1] - sizes[i] / 2);
      if (!wide) tops[2] = height - sizes[2] - 8;
      tops[2] = Math.min(tops[2], height - sizes[2] - 8); tops[0] = Math.max(8, tops[0]);
      tops[1] = clamp(tops[1], tops[0] + sizes[0] + gap, Math.max(tops[0] + sizes[0] + gap, tops[2] - sizes[1] - gap));
      tops[2] = Math.max(tops[2], tops[1] + sizes[1] + gap);
      boxes = tops.map((y, i) => ({ x, y, w, h: sizes[i] }));
      callouts.forEach((c, i) => { c.el.style.transform = `translate(${x}px, ${Math.round(tops[i])}px)`; });
    } else callouts.forEach(c => { c.el.style.transform = ''; });
    if (changed) scene?.resize(view);
    if (!flat.hidden) flat.innerHTML = drawFlat(l, look, view);
    place();
  }

  function place() {
    if (!l || !view) return;
    home.hidden = !scene || !scene.turned;
    const point = canvas.hidden ? flatPoint : p => scene.project(p);
    spots.labels.forEach((p, i) => {
      const [path, dot] = lines[i], b = boxes[i], [px, py] = point(p), x = b && clamp(px, b.x, b.x + b.w), y = b && clamp(py, b.y, b.y + b.h), off = stacked || (x === px && y === py);
      path.setAttribute('d', off ? '' : `M${x.toFixed(1)} ${y.toFixed(1)}L${px.toFixed(1)} ${py.toFixed(1)}`);
      dot.setAttribute('cx', px.toFixed(1)); dot.setAttribute('cy', py.toFixed(1)); dot.style.display = off ? 'none' : '';
    });
    const [rx, ry] = point(spots.rise), w = rise.offsetWidth, tall = rise.offsetHeight;
    rise.style.transform = `translate(${Math.round(clamp(rx - w - 4, 0, view.width - w))}px, ${Math.round(clamp(ry - tall / 2, 4, view.height - tall - 4))}px)`;
  }

  function speak(text) { spoken = text ?? spoken; flat.setAttribute('aria-label', spoken); canvas.setAttribute('aria-label', `${spoken} Arrow keys turn it, plus and minus zoom, space stops the water.`); }

  async function start3d() {
    if (scene || failed || !wanted || !l) return;
    try {
      const { createScene } = await import('../view/scene3d.js');
      if (scene || !wanted) return;
      scene = createScene(canvas, { still, onView: place, onLost: () => stop3d('stopped'), onSlow: () => { tooSlow = true; setPaused(true); } });
      if (!view) arrange();
      scene.resize(view); scene.show(l, look); scene.pause(paused);
      flat.hidden = true; canvas.hidden = pause.hidden = false; hint.hidden = remember.get('turned') === 'yes';
      setPaused(paused); watcher.observe(canvas); place();
    } catch (error) { console.warn('3D is not available here, the flat drawing stays.', error?.message); stop3d('start'); }
    onChange();
  }

  function stop3d(why) {
    failed = failed || Boolean(why); whyFlat = why; tooSlow = false;
    if (scene) { try { scene.dispose(); } catch { /* the graphics are already gone */ } }
    scene = null; watcher.disconnect();
    const fresh = makeCanvas(); canvas.replaceWith(fresh); canvas = fresh; // a used canvas cannot start again
    pause.hidden = home.hidden = hint.hidden = true; flat.hidden = false; speak(); arrange(); remark(); onChange();
  }

  const watcher = new IntersectionObserver(entries => scene?.seen(entries[entries.length - 1].isIntersecting));
  new ResizeObserver(() => arrange()).observe(frame);
  setPaused(paused);

  return {
    el, notes, tips, start3d,
    get three() { return scene ? 'on' : failed ? 'failed' : wanted ? 'waiting' : 'off'; },
    get drawn() { return drawn(); },
    get travelled() { return scene?.travelled ?? 0; },
    get moving() { return !paused && Boolean(look?.flowing); },
    set onChange(fn) { onChange = fn; },
    use3d(on) { wanted = on; failed = false; whyFlat = ''; remark(); remember.set('3d', on ? 'on' : 'off'); if (on) return start3d(); stop3d(''); return undefined; },
    stayFlat() { stop3d('stopped'); }, // for this visit only, the choice in the menu is not changed
    lose3d() { canvas.getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext(); },
    drawing(width, height) { const box = { width, height, inset: { left: 14, right: 14, top: 10, bottom: 10 } }; return drawFlat(l, look, box); },
    show(state, r, w, samples) {
      const solved = Boolean(r.values);
      if (solved) { l = layout(state.system, r.inputs); look = lookOf(r, r.inputs); }
      else {
        if (!l || l.system !== state.system) { const s = solve(sample(state.system)); l = layout(state.system, s.inputs); look = lookOf(s, s.inputs); }
        look = { ...look, speed: 0, flowing: false, pump: 0 };
      }
      el.classList.toggle('faded', !solved);
      callouts.forEach((c, i) => {
        const said = w.callouts[i];
        if (c.el.dataset.result !== (said.result ?? '')) { c.el.dataset.result = said.result ?? ''; fill(c.mark, said.result && icon(said.result)); }
        say(c.title, said.title); say(c.text, said.text); c.el.dataset.step = said.step ?? ''; c.el.disabled = !said.step;
      });
      rise.hidden = !w.rise; if (w.rise) { say(riseValue, w.rise.value); say(riseLabel, w.rise.label); rise.dataset.field = w.rise.field; rise.setAttribute('aria-label', `${w.rise.label} ${w.rise.value}, change it`); }
      say(most, `${plain(look.max)} m/s`); key.setAttribute('aria-label', `Water speed by colour: pale is 0, dark is ${plain(look.max)} m/s`); chip.hidden = !samples; say(chip, samples === 'all' ? 'Sample data' : 'Some sample data');
      const warnings = r.notes.join('\n'); if (tips.dataset.said !== warnings) { tips.dataset.said = warnings; fill(tips, r.notes.map(text => h('p', { class: 'tip' }, icon('info'), h('span', {}, text)))); }
      remark();
      speak(w.scene); arrange(); scene?.show(l, look);
    },
  };
}
