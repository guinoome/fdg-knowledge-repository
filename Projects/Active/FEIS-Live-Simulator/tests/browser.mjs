// The real page in a real browser. Run: node tests/browser.mjs [part of a name]
import assert from 'node:assert/strict';
import { serve, browser } from './serve.mjs';

const site = await serve(), wanted = process.argv[2] ?? '', tests = [], open = await browser();
const test = (name, run, alone = false) => { if (name.includes(wanted)) tests.push({ name, run, alone }); };

async function start({ width = 390, height = 844, touch = width < 900, in: b = open, before, ...more } = {}) {
  const context = await b.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, ...more }), page = await context.newPage(), errors = [], asked = [];
  page.setDefaultTimeout(10000);
  if (process.env.SLOW) await (await context.newCDPSession(page)).send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.SLOW) }); // as on a slow computer: SLOW=8
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('request', r => asked.push(r.url()));
  if (before) await page.addInitScript(before);
  await page.goto(site.url); await page.waitForSelector('body.ready');
  await page.waitForFunction(() => window.SIM.stage.three !== 'waiting', null, { timeout: 30000 });
  return Object.assign(page, {
    errors, asked, title: () => page.locator('.verdict .title').textContent(), detail: () => page.locator('.verdict .detail').textContent(),
    size: dn => page.locator('.segments label', { hasText: String(dn) }).click(), tile: id => page.locator(`[data-tile=${id}]`).innerText().then(t => t.replace(/\s+/g, ' ')),
    callout: i => page.locator(`[data-callout="${i}"]`).innerText().then(t => t.replace(/\s+/g, ' ').trim()),
    async type(id, text) { const input = page.locator(`#in-${id}, #${id}`).first(); await input.evaluate(el => { const d = el.closest('details'); if (d) d.open = true; }); await input.fill(text); await input.press('Enter'); await this.settled(); },
    until: (fn, arg) => page.waitForFunction(fn, arg), // waits for the thing itself: a fixed time is too short on a slow computer
    kept: (system, id, value) => page.waitForFunction(([s, i, v]) => String(JSON.parse(localStorage.getItem('feis-sim:now') ?? '{}').states?.[s]?.values[i]) === v, [system, id, value]), // stored, not only on the screen
    settled: () => page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))),
  });
}
const finish = async page => { assert.deepEqual(page.errors, []); assert.ok(page.asked.every(u => u.startsWith(site.url)), `a request left the page: ${page.asked.filter(u => !u.startsWith(site.url))}`); await page.context().close(); };

const WIDE = 'Verdana, "DejaVu Sans", sans-serif'; // about as wide as the letters on GitHub's computers

test('opens on the finished sample, and nothing leaves the page', async () => {
  const p = await start();
  assert.equal(await p.title(), 'Over limit: water speed'); assert.equal(await p.detail(), '1.59 m/s, your limit is 1.50. Not checked: suction.');
  assert.deepEqual([await p.callout(0), await p.callout(1), await p.callout(2)], ['Roof tank 1,000 L in 8.0 min', '1.59 m/s over your limit', 'Pump 18.1 m of head']);
  assert.deepEqual([await p.tile('flow'), await p.tile('power'), await p.tile('cost')], ['2.09 L/s water flow', '0.84 kW power used', '₱1.34 per m³, at ₱12/kWh']);
  assert.equal(await p.locator('.chip').textContent(), 'Sample data'); assert.match(await p.locator('.notes').textContent(), /larger than life/);
  assert.equal(await p.evaluate(() => window.SIM.stage.three), 'on'); assert.ok((await p.locator('.view').screenshot()).length > 25000, 'the 3D drawing is blank');
  assert.ok(p.asked.length > 10); await finish(p);
});

test('each check bar stops where its number stands, with the limit at three quarters', async () => {
  const p = await start(), bars = () => p.evaluate(() => Object.fromEntries([...document.querySelectorAll('li[data-check]')].map(li => { const m = li.querySelector('.meter'), tick = getComputedStyle(m, '::after'); return [li.dataset.check, m.hidden ? null : [Math.round(m.firstChild.getBoundingClientRect().width / m.getBoundingClientRect().width * 1000) / 10, Math.round((parseFloat(tick.left) + parseFloat(tick.width) / 2) / m.getBoundingClientRect().width * 100)]]; })));
  assert.deepEqual(await bars(), { speed: [79.4, 75], suction: null, pump: [44.7, 75] }); await p.type('npshNeeded', '2.5'); assert.deepEqual((await bars()).suction, [100, 75]); await finish(p);
});

test('one tap on DN50: everything changes together, and "before" stays in grey', async () => {
  const p = await start(); const top = await p.locator('.view').boundingBox();
  await p.locator('.verdict .main').click(); await p.settled();
  assert.equal(await p.title(), '1 check missing: suction'); assert.equal(await p.tile('flow'), '2.59 L/s water flow was 2.09'); assert.equal(await p.tile('cost'), '₱1.19 per m³, at ₱12/kWh was ₱1.34');
  assert.equal(await p.callout(1), '1.20 m/s within your limit'); assert.ok(await p.locator('.segments input[value="50"]').isChecked());
  assert.deepEqual(await p.locator('.keys li span').allTextContents(), ['Pump', 'Pipe DN50', 'DN40 before']); assert.equal(await p.locator('[data-line=beforepipe]').count(), 1);
  assert.deepEqual(await p.locator('.view').boundingBox(), top, 'the building jumped'); await finish(p);
});

test('"Type it" leads to the field, and the last check turns green', async () => {
  const p = await start(); await p.size(50); await p.locator('.verdict .main').click();
  assert.equal(await p.evaluate(() => document.activeElement.id), 'in-npshNeeded');
  await p.keyboard.type('2.5'); await p.until(() => document.querySelector('.verdict .title').textContent === 'Within your limits');
  assert.equal(await p.title(), 'Within your limits'); assert.match(await p.detail(), /licensed engineer or master plumber decides/);
  assert.equal(await p.locator('[data-field=npshNeeded] .tag').textContent(), 'yours'); await finish(p);
});

test('shut, off and too weak are told apart', async () => {
  const p = await start(); await p.type('valve', '0');
  assert.equal(await p.title(), 'Valve shut'); assert.equal(await p.callout(1), '0 m/s water stands still'); assert.equal(await p.tile('flow'), '0 L/s water flow was 2.09');
  await p.type('valve', '100'); await p.type('pumpSpeed', '0'); assert.equal(await p.title(), 'Pump is off'); assert.equal(await p.locator('.verdict .main').isVisible(), false);
  await p.type('pumpSpeed', '70'); assert.match(await p.title(), /^No flow: the pump is 1\.73 m short$/); await p.locator('.verdict .main').click(); await p.settled(); assert.match(await p.title(), /Over limit|check missing/); await finish(p);
});

test('typing: empty asks, a comma is explained, 1,000 and "13 m" are understood', async () => {
  const p = await start(); await p.type('lift', '');
  assert.equal(await p.title(), 'Type the lift to see a result'); assert.equal(await p.tile('flow').catch(() => 'gone'), 'gone'); assert.deepEqual(await p.locator('.tile b').allTextContents(), ['\u2013', '\u2013', '\u2013']); assert.ok(await p.locator('.stage.faded').count());
  await p.type('lift', '13,5'); assert.equal(await p.locator('#error-lift').textContent(), 'Use a point: 13.5'); assert.equal(await p.locator('#in-lift').getAttribute('aria-invalid'), 'true');
  await p.type('lift', '13 m'); assert.equal(await p.tile('flow'), '2.09 L/s water flow'); assert.equal(await p.locator('#in-lift').inputValue(), '13'); assert.equal(await p.locator('[data-field=lift] .tag').textContent(), 'yours');
  assert.equal(await p.evaluate(() => document.activeElement === document.body && !document.body.classList.contains('typing')), true, 'the keyboard stays open after Done');
  await p.type('lift', '13 m'); assert.equal(await p.locator('#in-lift').inputValue(), '13');
  await p.type('tankVolume', '2,000'); assert.match(await p.callout(0), /2,000 L in 16\.0 min/); assert.equal(await p.locator('.chip').textContent(), 'Some sample data');
  await p.type('length', '5'); assert.match(await p.detail(), /shorter than the lift/); await finish(p);
});

test('in the phone app the controls make room for the keyboard, also when the phone reports no touch screen', async () => {
  const p = await start({ touch: false, before: () => { window.FEISNative = {}; } }), below = () => p.waitForFunction(() => document.querySelector('.dock').getBoundingClientRect().top >= innerHeight, null, { timeout: 2000 }), dock = () => p.evaluate(() => document.querySelector('.dock').getBoundingClientRect().bottom <= innerHeight + 1);
  assert.ok(await dock()); await p.locator('#in-lift').evaluate(el => { el.closest('details').open = true; el.focus(); }); await below();
  await p.keyboard.press('Enter'); await p.waitForFunction(() => document.querySelector('.dock').getBoundingClientRect().bottom <= innerHeight + 1, null, { timeout: 5000 }); assert.equal(await p.evaluate(() => document.activeElement === document.body), true, 'the keyboard stays open after Done'); await finish(p);
});

test('Auto picks the smallest size that fits, or says why none does', async () => {
  const p = await start(); await p.locator('.auto').click(); await p.settled();
  assert.ok(await p.locator('.segments input[value="50"]').isChecked()); assert.match(await p.locator('.toast').textContent(), /DN50 is the smallest size that fits/);
  await p.type('maxSpeed', '0.5'); await p.locator('.auto').click(); assert.match(await p.locator('.toast').textContent(), /None of DN25 to DN65 fits/); await finish(p);
});

test('Auto does not say that a size fits while another check is over its limit', async () => {
  const p = await start(); await p.type('npshNeeded', '12');
  for (let i = 0; i < 2; i++) { await p.locator('.auto').click(); await p.settled(); assert.match(await p.title(), /Over limit: suction/); const said = await p.locator('.toast').textContent(); assert.match(said, /DN50.*[Ss]till over its limit: suction/); assert.doesNotMatch(said, /fits/); }
  await finish(p);
});

test('work is still there after a reload, in every system', async () => {
  const p = await start(); await p.size(50); await p.type('lift', '15'); await p.locator('[data-system=tap]').click(); await p.type('demand', '0.9'); await p.kept('tap', 'demand', '0.9');
  await p.reload(); await p.waitForSelector('body.ready');
  assert.equal(await p.locator('#demand').inputValue(), '0.9'); assert.equal(await p.locator('[aria-current=true]').textContent(), 'Top tap');
  await p.locator('[data-system=tank]').click(); assert.equal(await p.locator('#in-lift').inputValue(), '15'); assert.ok(await p.locator('.segments input[value="50"]').isChecked()); await finish(p);
});

test('damaged work and a full memory both say so, and the app goes on', async () => {
  const p = await start({ before: () => { if (!sessionStorage.done) { sessionStorage.done = 1; localStorage.setItem('feis-sim:now', '{"half'); } } });
  assert.match(await p.locator('.toast').textContent(), /could not be read/); assert.equal(await p.title(), 'Over limit: water speed'); await finish(p);
  const q = await start({ before: () => { Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError'); }; } });
  await q.size(50); await q.until(() => document.querySelector('.verdict .title').textContent === '1 check missing: suction' && /Not saved/.test(document.querySelector('.unsaved').textContent)); await finish(q);
});

test('one drag of a slider counts as one change', async () => {
  const p = await start(), box = await p.locator('#pumpSpeed-slide').boundingBox(), y = box.y + 35, x = share => box.x + 12 + share * (box.width - 24);
  await p.mouse.move(x(1), y); await p.mouse.down(); for (const s of [0.97, 0.94, 0.92, 0.9]) { await p.mouse.move(x(s), y); await p.settled(); } await p.mouse.up(); await p.settled();
  const speed = Number(await p.locator('#pumpSpeed').inputValue()); assert.ok(speed > 84 && speed < 95, `slider at ${speed}`); assert.match(await p.tile('flow'), /was 2\.09$/); assert.match((await p.locator('.keys li span').allTextContents()).at(-1), /Pump at 100% before/);
  await p.locator('[aria-label="Less pump speed"]').click(); await p.settled(); assert.equal(Number(await p.locator('#pumpSpeed').inputValue()), speed - 1); assert.doesNotMatch(await p.tile('flow'), /was 2\.09$/); await finish(p);
});

// Metres per second of the drawn water, read from frame to frame for a while. "busy" makes every frame that many milliseconds slower.
const pace = (page, { ms = 1500, busy = 0 } = {}) => page.evaluate(async ({ ms, busy }) => {
  const frame = () => new Promise(done => requestAnimationFrame(t => { const from = performance.now(); while (performance.now() - from < busy); done(t); })), stage = window.SIM.stage;
  await frame(); const t0 = await frame(), a = stage.travelled; let t = t0, frames = 0; while (t - t0 < ms) { t = await frame(); frames++; }
  return { speed: (stage.travelled - a) / (t - t0) * 1000, each: (t - t0) / frames, moving: stage.moving };
}, { ms, busy });

// Stop, then play, as a person would. After that the guard for slow phones leaves the water alone.
const letItMove = async page => { const button = page.locator('.buttons button').first(); if (await page.evaluate(() => window.SIM.stage.moving)) await button.click(); await button.click(); return button; };

test('the water moves at the calculated speed, and stops when it should', async () => {
  const p = await start(), button = await letItMove(p), free = await pace(p); assert.ok(Math.abs(free.speed - 1.59) < 0.12, `drawn at ${free.speed} m/s, one frame takes ${free.each} ms`);
  await button.click(); assert.equal((await pace(p, { ms: 400 })).speed, 0); await button.click(); await p.type('valve', '0'); assert.equal((await pace(p, { ms: 400 })).speed, 0); await finish(p);
}, true);

test('on a slow phone the water still moves at its calculated speed', async () => {
  const p = await start(); await letItMove(p); const slow = await pace(p, { ms: 1600, busy: 150 });
  assert.ok(slow.each > 140, `frames of ${slow.each} ms are not slow`); assert.ok(Math.abs(slow.speed - 1.59) < 0.2, `drawn at ${slow.speed} m/s, one frame takes ${slow.each} ms`); await finish(p);
}, true);

test('a phone that draws too slowly gets still water and the reason, and play still works', async () => {
  const p = await start(), button = p.locator('.buttons button').first(), notes = () => p.locator('.notes').textContent();
  let moving = true; for (let i = 0; i < 10 && moving; i++) ({ moving } = await pace(p, { ms: 700, busy: 100 }));
  assert.equal(moving, false, 'the drawing never stopped by itself'); assert.equal(await button.getAttribute('aria-label'), 'Let the water move'); assert.match(await notes(), /draws slowly, so the water stands still\. Press play/);
  await button.click(); const again = await pace(p, { ms: 2600, busy: 100 }); assert.equal(again.moving, true, 'play was undone by the guard'); assert.ok(Math.abs(again.speed - 1.59) < 0.2, `drawn at ${again.speed} m/s`); assert.doesNotMatch(await notes(), /draws slowly/); await finish(p);
}, true);

test('a phone that needs most of a second for one picture is relieved within five seconds', async () => {
  const p = await start(); const { moving } = await pace(p, { ms: 4600, busy: 700 }); assert.equal(moving, false, 'still drawing at one picture a second'); await finish(p);
}, true);

test('the water keeps moving while a finger turns the building', async () => {
  const p = await start({ touch: false }), v = await p.locator('.view').boundingBox(); await letItMove(p);
  await p.mouse.move(v.x + 150, v.y + 150); await p.mouse.down(); const drawn = pace(p, { ms: 1200 }); let done = false; drawn.then(() => { done = true; });
  for (let i = 0; !done; i++) await p.mouse.move(v.x + 150 + 40 * Math.sin(i / 6), v.y + 150); await p.mouse.up();
  const { speed, each } = await drawn; assert.ok(Math.abs(speed - 1.59) < 0.2, `drawn at ${speed} m/s, one frame takes ${each} ms`); await finish(p);
}, true);

test('with animations switched off on the phone, nothing moves until asked', async () => {
  const p = await start({ reducedMotion: 'reduce' }), at = () => p.evaluate(() => window.SIM.stage.travelled);
  await p.waitForTimeout(700); assert.equal(await at(), 0); assert.equal(await p.locator('.buttons button').first().getAttribute('aria-label'), 'Let the water move');
  await p.locator('.buttons button').first().click(); await p.until(() => window.SIM.stage.travelled > 0.3); await finish(p);
});

test('without 3D the flat drawing does the job', async () => {
  const plain = await browser(['--disable-3d-apis']); try {
    const p = await start({ in: plain }); assert.equal(await p.evaluate(() => window.SIM.stage.three), 'failed'); assert.ok(await p.locator('.flat svg').isVisible()); assert.equal(await p.locator('canvas').isVisible(), false);
    assert.match(await p.locator('.notes').textContent(), /flat drawing, because the 3D one could not start here\. Updating your browser may help\./);
    await p.size(50); await p.settled(); assert.equal(await p.callout(1), '1.20 m/s within your limit'); p.errors.length = 0; await finish(p); // the browser itself reports the missing 3D
  } finally { await plain.close(); }
  const q = await start(); await q.evaluate(() => window.SIM.stage.lose3d()); await q.waitForFunction(() => window.SIM.stage.three === 'failed'); assert.ok(await q.locator('.flat svg').isVisible()); assert.match(await q.locator('.notes').textContent(), /The 3D drawing stopped, so this is the flat drawing\. You can switch 3D back on in the menu\./);
  await q.locator('#menu').click(); await q.locator('.menu button', { hasText: 'Use the 3D building' }).click(); await q.waitForFunction(() => window.SIM.stage.three === 'on'); assert.ok(await q.locator('canvas').isVisible()); assert.doesNotMatch(await q.locator('.notes').textContent(), /flat drawing/);
  await q.locator('#menu').click(); await q.locator('.menu button', { hasText: 'Use the flat drawing' }).click(); assert.ok(await q.locator('.flat svg').isVisible()); await finish(q);
});

test('a web engine too old for the 3D library gets the flat drawing, the numbers and the reason', async () => {
  const context = await open.newContext({ viewport: { width: 360, height: 740 } }), page = await context.newPage(); page.setDefaultTimeout(10000);
  await page.addInitScript(() => { window.FEISNative = {}; }); await page.route('**/three.core.js', r => r.fulfill({ contentType: 'text/javascript', body: 'export class A { static ??? }' })); // as unreadable as the real file is for an engine from 2020
  await page.goto(site.url); await page.waitForFunction(() => window.SIM?.stage.three === 'failed'); assert.equal(await page.locator('.verdict .title').textContent(), 'Over limit: water speed'); assert.ok(await page.locator('.flat svg').isVisible());
  assert.match(await page.locator('.notes').textContent(), /could not start here\. Updating \u201cAndroid System WebView\u201d in the Play Store may help\./); await context.close();
});

test('warnings from the engine show under the building, in the report and in the shared text', async () => {
  const p = await start({ width: 360, height: 740, before: () => { window.FEISNative = { share: text => { window.sharedText = text; } }; } }), tips = () => p.locator('.tip').allInnerTexts();
  assert.deepEqual(await tips(), []); await p.type('valve', '10');
  for (const [width, height, letters] of [[390, 844, ''], [360, 740, ''], [1366, 768, ''], [390, 844, WIDE], [360, 740, WIDE], [1366, 768, WIDE], [360, 740, '']]) { // whole, on the first screen, not behind the controls
    await p.evaluate(font => { document.body.style.fontFamily = font; }, letters); await p.setViewportSize({ width, height: height - 1 }); await p.setViewportSize({ width, height }); await p.settled(); await p.waitForTimeout(120); const at = await p.evaluate(() => { const t = document.querySelector('.tip').getBoundingClientRect(), d = document.querySelector('.dock').getBoundingClientRect(); return { bottom: t.bottom, free: innerWidth < 900 ? d.top : innerHeight }; });
    assert.ok(at.bottom <= at.free, `${width}x${height}${letters && ' with wide letters'}: the warning ends at ${at.bottom}, free down to ${at.free}`);
  }
  const slow = 'Slow water: under about 0.6 m/s, dirt and air may settle in the pipe.'; assert.deepEqual(await tips(), [slow]);
  await p.evaluate(() => window.SIM.text(2)); assert.deepEqual(await inspected(p), []); await p.evaluate(() => window.SIM.text(1)); await p.settled();
  await p.locator('.actions button', { hasText: 'Report' }).click(); assert.ok((await p.locator('dialog .report').innerText()).includes(slow)); await p.locator('dialog button', { hasText: 'Share' }).click(); assert.ok((await p.evaluate(() => window.sharedText)).includes(slow));
  await p.evaluate(() => window.SIM.back()); await p.type('valve', '100'); assert.deepEqual(await tips(), []); await finish(p);
});

test('the building turns, zooms and comes back; the page still scrolls', async () => {
  const p = await start({ touch: false }), v = await p.locator('.view').boundingBox(), back = p.locator('[aria-label="Turn the building back"]'); assert.equal(await back.isVisible(), false);
  const line = () => p.locator('.leads path').first().getAttribute('d'), was = await line();
  await p.mouse.move(v.x + 150, v.y + 150); await p.mouse.down(); await p.mouse.move(v.x + 230, v.y + 150, { steps: 4 }); await p.mouse.up(); await back.waitFor();
  await p.until(old => document.querySelector('.leads path').getAttribute('d') !== old, was); assert.equal(await p.locator('.hint').isVisible(), false);
  await back.click(); await p.until(old => { const n = s => s.match(/[\d.]+/g).map(Number), now = n(document.querySelector('.leads path').getAttribute('d')); return n(old).every((x, i) => Math.abs(x - now[i]) < 1.5); }, was);
  assert.equal(await p.locator('canvas').evaluate(c => getComputedStyle(c).touchAction), 'pan-y'); await finish(p);
});

test('a finger that moves up or down scrolls the page, also from the building and the chart', async () => {
  const p = await start(), screen = await p.context().newCDPSession(p), line = () => p.locator('.leads path').first().getAttribute('d'), was = await line();
  const finger = async (part, by) => { // rests before it lifts, so that the page does not glide on
    const b = await p.locator(part).boundingBox(), x = b.x + b.width / 2, y = b.y + b.height / 2, from = await p.evaluate(() => scrollY), send = (type, ...at) => screen.send('Input.dispatchTouchEvent', { type, touchPoints: at.map(y => ({ x, y })) });
    await send('touchStart', y); for (let i = 1; i <= 10; i++) await send('touchMove', y + by * i / 10); await p.waitForTimeout(120); await send('touchMove', y + by); await send('touchEnd');
    await p.until(([from, by]) => (from - scrollY) / by > .6, [from, by]);
  };
  await finger('canvas', -150); await finger('canvas', 150); assert.equal(await line(), was, 'the building turned as well');
  await p.locator('.plot svg').evaluate(e => e.scrollIntoView({ block: 'center' })); await finger('.plot svg', 120); await finger('.plot svg', -120); await finish(p);
});

const SIZES = [[320, 640], [360, 640], [360, 720], [390, 844], [430, 932], [600, 960], [768, 1024], [740, 360], [844, 390], [1024, 768], [1366, 768], [1920, 1080]];
const inspect = () => {
  const seen = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 1.5 && r.height > 1.5 && s.visibility !== 'hidden' && s.display !== 'none' && !el.closest('.sr, #paper'); };
  const out = [], name = el => `${el.tagName.toLowerCase()}.${el.className?.baseVal ?? el.className} "${(el.textContent || el.id).trim().slice(0, 24)}"`, wide = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > wide + 1) out.push(`page is ${document.documentElement.scrollWidth} wide in ${wide}`);
  for (const el of document.querySelectorAll('body *')) {
    if (!seen(el)) continue; const r = el.getBoundingClientRect();
    if (!el.closest('svg, .leads') && (r.right > wide + 1.5 || r.left < -1.5)) out.push(`outside: ${name(el)}`);
    if (el.matches('button, summary, .box, .segments label, input[type=range], .save input') && (r.height < 47.5 || r.width < 43.5)) out.push(`small target ${Math.round(r.width)}x${Math.round(r.height)}: ${name(el)}`);
    if (!el.children.length && el.textContent.trim() && el.scrollWidth > el.clientWidth + 1 && el.clientWidth && getComputedStyle(el).display !== 'inline' && !el.matches('input')) out.push(`cut text: ${name(el)}`);
  }
  const view = document.querySelector('.view').getBoundingClientRect(), marks = [...document.querySelectorAll('.callout, .rise, .legend, .buttons button')].filter(seen).map(el => ({ el, r: el.getBoundingClientRect() }));
  marks.forEach(({ el, r }, i) => { for (const m of marks.slice(i + 1)) if (r.left < m.r.right - 1 && m.r.left < r.right - 1 && r.top < m.r.bottom - 1 && m.r.top < r.bottom - 1) out.push(`overlap: ${name(el)} and ${name(m.el)}`); });
  for (const { el, r } of marks) if (!document.querySelector('.stacked') && (r.top < view.top - 1 || r.bottom > view.bottom + 1)) out.push(`leaves the drawing: ${name(el)}`);
  return out;
};

// What is still wrong once the page has come to rest. A busy computer needs a moment longer.
async function inspected(page) { let found; for (let i = 0; i < 12; i++) { await page.settled(); await page.waitForTimeout(80); found = await page.evaluate(inspect); if (!found.length) break; } return found; }

for (const system of ['tank', 'tap', 'loop']) test(`nothing is cut, covered or too small to touch, on 12 screens: ${system}`, async () => {
  const p = await start(), found = []; if (system !== 'tank') await p.locator(`[data-system=${system}]`).click();
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  for (const [width, height] of SIZES) { await p.setViewportSize({ width, height }); found.push(...(await inspected(p)).map(x => `${width}x${height} ${x}`)); }
  assert.deepEqual(found, []); await finish(p);
});

test('text at 130%, 160% and 200%: nothing is cut or out of reach', async () => {
  const found = [];
  for (const [width, height] of [[360, 720], [412, 915]]) for (const scale of [130, 160, 200]) {
    const p = await start({ width, height, before: `document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = '${scale}%'; })` });
    found.push(...(await inspected(p)).map(x => `${width} at ${scale}% ${x}`)); const over = await p.locator('.dock').evaluate(el => (getComputedStyle(el).position === 'static' ? 0 : el.offsetHeight / innerHeight)); if (over > 0.45) found.push(`${width} at ${scale}%: the controls cover ${Math.round(over * 100)}% of the screen`); await finish(p);
  }
  assert.deepEqual(found, []);
});

test('with much wider letters than on this computer, nothing is cut either', async () => {
  const look = async ([width, height, scale]) => {
    const p = await start({ width, height, before: `document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = '${scale}%'; document.body.style.fontFamily = '${WIDE}'; })` }), found = [];
    for (const system of ['tank', 'tap', 'loop']) { await p.evaluate(id => document.querySelector(`[data-system=${id}]`).click(), system); found.push(...(await inspected(p)).map(x => `${system} ${width} at ${scale}% ${x}`)); }
    await finish(p); return found;
  };
  assert.deepEqual([...await look([360, 720, 200]), ...await look([360, 720, 100]), ...await look([1366, 768, 100])], []);
});

test('the large-text layout switches off again when it is no longer needed', async () => {
  const p = await start(), look = () => p.evaluate(() => `${document.body.classList.contains('dock-flow') ? 'flowing' : 'fixed'} controls, ${document.querySelector('.stage').classList.contains('stacked') ? 'stacked' : 'placed'} labels, controls end at ${document.body.classList.contains('dock-flow') ? '-' : Math.round(document.querySelector('.dock').getBoundingClientRect().bottom)}`);
  const becomes = async wanted => { let now; for (let i = 0; i < 40 && now !== wanted; i++) { now = await look(); if (now !== wanted) await p.waitForTimeout(100); } assert.equal(now, wanted); };
  const normal = 'fixed controls, placed labels, controls end at 844', large = 'flowing controls, stacked labels, controls end at -', text = size => p.evaluate(s => { document.documentElement.style.fontSize = s; }, size);
  await becomes(normal); await text('200%'); await becomes(large); await text(''); await becomes(normal);
  await p.setViewportSize({ width: 230, height: 300 }); await becomes(large); await p.setViewportSize({ width: 390, height: 844 }); await becomes(normal); await finish(p);
});

test('first screen: verdict, building and controls are all visible at once', async () => {
  for (const [width, height] of [[360, 720], [390, 844], [412, 800]]) {
    const p = await start({ width, height }), box = s => p.locator(s).boundingBox(), dock = await box('.dock'), pump = await box('[data-callout="2"]');
    assert.ok(pump.y + pump.height <= dock.y + 1, `${width}: the pump label is under the controls`); assert.ok(Math.abs(dock.y + dock.height - height) < 1); await finish(p);
  }
});

test('keyboard only: everything can be reached and used', async () => {
  const p = await start({ width: 1366, height: 768 }), reached = new Set();
  for (let i = 0; i < 70; i++) { await p.keyboard.press('Tab'); reached.add(await p.evaluate(() => { const a = document.activeElement; return a.id || a.dataset.system || a.dataset.callout || a.dataset.tile || a.name || a.className?.baseVal || a.className || a.tagName; })); }
  for (const needed of ['tank', 'loop', 'menu', 'main', 'solid', 'rise', '1', 'size', 'auto', 'pumpSpeed-slide', 'pumpSpeed', 'valve-slide', 'flow', 'SUMMARY']) assert.ok(reached.has(needed), `never reached ${needed}: ${[...reached].join(' ')}`);
  await p.locator('#pumpSpeed-slide').focus(); await p.keyboard.press('ArrowLeft'); await p.settled(); assert.equal(await p.locator('#pumpSpeed').inputValue(), '99');
  await p.locator('.segments input[value="40"]').focus(); await p.keyboard.press('ArrowRight'); await p.settled(); assert.ok(await p.locator('.segments input[value="50"]').isChecked());
  await p.locator('[data-tile=power]').focus(); await p.keyboard.press('Enter'); assert.equal(await p.evaluate(() => document.activeElement.closest('.step').id), 'step-power');
  await p.keyboard.press('Escape'); await p.settled(); assert.equal(await p.evaluate(() => document.activeElement.dataset.tile), 'power');
  await p.locator('canvas').focus(); await p.keyboard.press('ArrowLeft'); await p.locator('[aria-label="Turn the building back"]').waitFor();
  await p.locator('.plot svg').focus(); await p.keyboard.press('ArrowRight'); assert.match(await p.locator('.reading').textContent(), /^At \d\.\d\d L\/s$/); await finish(p);
});

// Android reads a box that can take the focus as one piece: its own label replaces every word inside it.
test('a screen reader on Android reaches every text: no box swallows the words inside it', async () => {
  const p = await start(), found = [], look = async name => found.push(...(await p.evaluate(() => {
    const seen = e => e.getClientRects().length > 0 && !e.closest('[aria-hidden=true]'), out = [];
    for (const e of document.querySelectorAll('[tabindex]')) if (seen(e) && e.getAttribute('role') !== 'img' && e.querySelector('h1, h2, h3, p, li, div, section')) out.push(`${e.className} can take the focus, so it is read as "${(e.getAttribute('aria-label') ?? e.innerText).slice(0, 40)}"`);
    for (const e of document.querySelectorAll('button[aria-label], a[aria-label], summary[aria-label]')) { const label = e.getAttribute('aria-label').toLowerCase(), lost = e.innerText.toLowerCase().split(/\s+/).filter(word => word && !label.includes(word)); if (seen(e) && lost.length) out.push(`"${label}" leaves out "${lost.join(' ')}"`); }
    return out;
  })).map(x => `${name}: ${x}`));
  await look('sample'); await p.evaluate(() => document.querySelector('.segments input[value="50"]').click()); await look('one check missing'); await p.type('npshNeeded', '2.5'); assert.equal(await p.title(), 'Within your limits'); await look('all green');
  await p.type('valve', '0'); await look('valve shut'); await p.type('lift', ''); await look('asking'); await p.type('lift', '13'); await p.type('valve', '100');
  await p.locator('[data-tile=power]').click(); await look('steps'); await p.evaluate(() => window.SIM.back()); await p.locator('.actions button', { hasText: 'Report' }).click(); await look('report'); await p.evaluate(() => window.SIM.back()); await p.locator('#menu').click(); await look('menu'); await p.evaluate(() => window.SIM.back());
  for (const system of ['tap', 'loop']) { await p.evaluate(id => document.querySelector(`[data-system=${id}]`).click(), system); await p.settled(); await look(system); }
  assert.deepEqual([...new Set(found)], []); await finish(p);
});

test('steps show the formula, the numbers and the source', async () => {
  const p = await start(); await p.locator('[data-callout="1"]').click(); const step = p.locator('#step-speed');
  assert.match(await step.innerText(), /1\.59 m\/s/); assert.match(await step.innerText(), /FEIS-F-PLB-010/); assert.match(await step.innerText(), /Checked by an engineer: no/); assert.ok(await step.evaluate(el => el.classList.contains('here')));
  assert.deepEqual(await p.evaluate(() => [window.SIM.back(), window.SIM.back()]), [true, false], 'the second press was lost on a closed panel'); assert.equal(await p.locator('dialog').count(), 0); await finish(p);
});

test('the report marks samples, and goes out as paper or text', async () => {
  const p = await start({ before: () => { window.printed = 0; window.print = () => { window.printed++; }; navigator.share = async d => { window.sharedText = d.text; }; } });
  await p.type('lift', '14'); await p.locator('.actions button', { hasText: 'Report' }).click(); const text = await p.locator('dialog .report').innerText();
  assert.match(text, /Water study: roof tank/); assert.match(text, /Over limit: water speed/); assert.match(text, /made-up samples/); assert.match(text, /Lift\s+14 m\s+yours/); assert.match(text, /Pipe length\s+28 m\s+sample/); assert.match(text, /not a signed design/); assert.match(text, /water hammer/); assert.ok(await p.locator('dialog .picture svg').isVisible());
  await p.locator('dialog button', { hasText: 'Share' }).click(); const shared = await p.evaluate(() => window.sharedText); assert.match(shared, /RESULT: Over limit: water speed/); assert.match(shared, /Lift 14 m \(yours\)/); assert.match(shared, /Suction: Not checked/); assert.doesNotMatch(shared, /undefined|NaN|null/);
  await p.locator('dialog button', { hasText: 'Print' }).click(); assert.equal(await p.evaluate(() => window.printed), 1); await p.emulateMedia({ media: 'print' });
  assert.ok(await p.locator('#paper .report').isVisible()); assert.equal(await p.locator('.head').isVisible(), false); assert.equal(await p.locator('dialog').isVisible(), false); await finish(p);
});

test('a number set on the main screen counts as a sample until the user sets it', async () => {
  for (const [system, id, value] of [['tap', 'demand', '1.1'], ['loop', 'height', '12']]) {
    const p = await start(); await p.locator(`[data-system=${system}]`).click(); await p.settled();
    await p.evaluate(async () => { for (const input of document.querySelectorAll('.fields .box input')) { input.closest('details').open = true; input.focus(); input.dispatchEvent(new Event('change')); input.blur(); } }); await p.settled();
    const report = async () => { await p.locator('.actions button', { hasText: 'Report' }).click(); const text = await p.locator('dialog .report').innerText(); await p.evaluate(() => window.SIM.back()); return text; };
    assert.ok(await p.locator('.chip').isVisible(), `${system}: no sample is marked`); assert.equal(await p.locator('.chip').textContent(), 'Some sample data', system); assert.match(await report(), /1 of the numbers below is a made-up sample/, system);
    await p.type(id, value); assert.equal(await p.locator('.chip').isVisible(), false); const text = await report(); assert.match(text, /no other number is a sample/i); assert.doesNotMatch(text, /typed by the user/); await finish(p);
  }
});

test('inside the phone app: text size, a stopped 3D drawing, print, share and update', async () => {
  const p = await start({ before: () => { window.asked = []; window.FEISNative = { fontScale: () => 1.3, flatOnly: () => true, ready: () => window.asked.push('ready'), print: t => window.asked.push(`print ${t}`), share: t => window.asked.push(`share ${/RESULT: Over limit/.test(t)}`), checkForUpdate: () => window.asked.push('update') }; } });
  const text = () => p.evaluate(() => getComputedStyle(document.documentElement).fontSize), menu = async item => { await p.locator('#menu').click(); await p.locator('.menu button', { hasText: item }).click(); };
  assert.equal(await text(), '20.8px'); await p.evaluate(() => window.SIM.text(3)); assert.equal(await text(), '32px'); await p.evaluate(() => window.SIM.text(1)); assert.equal(await text(), '16px');
  assert.equal(await p.evaluate(() => window.SIM.stage.three), 'failed'); assert.ok(await p.locator('.flat svg').isVisible()); assert.match(await p.locator('.toast').textContent(), /3D drawing stopped/);
  await menu('Use the 3D building'); await p.waitForFunction(() => window.SIM.stage.three === 'on');
  await menu('Report'); await p.locator('dialog button', { hasText: 'Print' }).click(); await p.locator('dialog button', { hasText: 'Share' }).click(); await p.evaluate(() => window.SIM.back());
  await menu('Look for an update'); assert.deepEqual(await p.evaluate(() => window.asked), ['ready', 'print Water study: roof tank', 'share true', 'update']);
  await menu('About'); assert.match(await p.locator('dialog').innerText(), /asks GitHub if there is a newer version\. Your numbers are never sent/); await finish(p);
});

test('the licence of the 3D library can be read in the app', async () => {
  const p = await start(); await p.locator('#menu').click(); await p.locator('.menu button', { hasText: 'About' }).click(); assert.doesNotMatch(await p.locator('dialog').innerText(), /GitHub/);
  await p.locator('dialog button', { hasText: 'Read the licence' }).click(); await p.locator('dialog pre').waitFor(); assert.match(await p.locator('dialog pre').textContent(), /MIT License[\s\S]*three\.js authors[\s\S]*WITHOUT WARRANTY OF ANY KIND/); await finish(p);
});

test('saved work: save, open, delete, undo, and names are only text', async () => {
  const p = await start(), nasty = '<img src=x onerror=window.hit=1>'; await p.size(50); const panel = () => p.locator('.actions button', { hasText: 'Saved work' }).click();
  await panel(); await p.locator('.save button').click(); assert.match(await p.locator('.save .error').textContent(), /Give your work a name/);
  await p.locator('#work-name').fill(nasty); await p.locator('.save button').click(); assert.equal(await p.locator('.work b').textContent(), nasty); await p.evaluate(() => window.SIM.back());
  await p.size(25); await p.settled(); await panel(); await p.locator('.work .open').click(); await p.settled(); assert.ok(await p.locator('.segments input[value="50"]').isChecked());
  await panel(); await p.locator('.work .round').click(); assert.match(await p.locator('.work .gone').textContent(), /Deleted/); await p.locator('.work .plain').click(); assert.equal(await p.locator('.work b').count(), 1);
  assert.equal(await p.evaluate(() => window.hit), undefined); assert.equal(await p.locator('.work img').count(), 0); await finish(p);
});

test('saved work: nothing is replaced or thrown away without a word and a way back', async () => {
  const p = await start(), panel = () => p.locator('.actions button', { hasText: 'Saved work' }).click(), save = async name => { await panel(); await p.locator('#work-name').fill(name); await p.locator('.save button').first().click(); };
  await p.type('lift', '9'); await save('House'); await p.evaluate(() => window.SIM.back()); await p.type('lift', '10');
  await p.locator('[data-system=tap]').click(); await p.type('demand', '0.7'); await save('House'); const said = p.locator('.save .replaced');
  assert.match(await said.textContent(), /replaced.*House.*Roof tank/); await said.locator('button').click(); assert.match(await p.locator('.work .open').textContent(), /Roof tank/); assert.equal(await p.locator('.work b').count(), 1);
  await p.locator('.work .open').click(); await p.settled(); assert.equal(await p.locator('#in-lift').inputValue(), '9'); assert.match(await p.locator('.toast').textContent(), /Opened House/); await p.kept('tank', 'lift', '9');
  await p.locator('.toast button').click(); await p.settled(); assert.equal(await p.locator('[aria-current=true]').textContent(), 'Top tap'); assert.equal(await p.locator('#demand').inputValue(), '0.7');
  await p.locator('[data-system=tank]').click(); await p.settled(); assert.equal(await p.locator('#in-lift').inputValue(), '10', 'the last numbers of the opened system are gone'); await p.type('lift', '11'); await panel(); await p.locator('.work .open').click(); await p.kept('tank', 'lift', '9'); await p.locator('.toast button').click(); await p.settled(); assert.equal(await p.locator('#in-lift').inputValue(), '11'); await p.kept('tank', 'lift', '11');
  await p.reload(); await p.waitForSelector('body.ready'); assert.equal(await p.locator('#in-lift').inputValue(), '11'); await finish(p);
});

test('saved work that cannot be read is said on its panel', async () => {
  const p = await start({ before: () => localStorage.setItem('feis-sim:work', '{{') }); await p.locator('.actions button', { hasText: 'Saved work' }).click(); assert.match(await p.locator('dialog').innerText(), /could not be read/); await finish(p);
});

test('start again can be undone', async () => {
  const p = await start(); await p.type('lift', '9'); await p.locator('#menu').click(); await p.locator('.menu button', { hasText: 'Start again' }).click(); await p.settled(); assert.equal(await p.locator('#in-lift').inputValue(), '13');
  await p.locator('.toast button').click(); await p.settled(); assert.equal(await p.locator('#in-lift').inputValue(), '9'); await finish(p);
});

test('all text is readable: contrast of at least 4.5 to 1', async () => {
  const measure = () => {
    const rgb = c => { const m = c.match(/[\d.]+/g).map(Number); return { r: m[0], g: m[1], b: m[2], a: m[3] ?? 1 }; }, lum = ({ r, g, b }) => [r, g, b].map(v => v / 255).map(v => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
    const bad = []; for (const el of document.querySelectorAll('body *')) {
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue; const s = getComputedStyle(el), r = el.getBoundingClientRect(); if (!r.width || s.visibility === 'hidden' || el.closest('.sr, :disabled, .faded .view') || (r.width <= 1)) continue;
      let up = el, back = null; while (up && !back) { const c = rgb(getComputedStyle(up).backgroundColor); if (c.a > 0.95) back = c; up = up.parentElement; }
      const ink = rgb(el.closest('svg') ? s.fill : s.color), [a, b] = [lum(ink), lum(back ?? { r: 255, g: 255, b: 255 })].sort((x, y) => y - x), ratio = (a + 0.05) / (b + 0.05), px = parseFloat(s.fontSize), large = px >= 24 || (px >= 18.66 && Number(s.fontWeight) >= 700);
      if (ratio < (large ? 3 : 4.5)) bad.push(`${ratio.toFixed(2)} "${el.textContent.trim().slice(0, 30)}" ${el.className?.baseVal ?? el.className}`);
    } return bad;
  };
  const p = await start(), found = []; const look = async where => found.push(...(await p.evaluate(measure)).map(x => `${where}: ${x}`));
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; })); await look('over'); await p.size(50); await p.settled(); await look('missing'); await p.type('npshNeeded', '2.5'); await look('within'); await p.type('valve', '0'); await look('shut'); await p.type('lift', ''); await look('asked'); await p.type('lift', '13,5'); await look('wrong');
  await p.type('lift', '13'); await p.type('valve', '100'); await p.locator('[data-tile=power]').click(); await look('steps'); await p.evaluate(() => window.SIM.back()); await p.locator('.actions button', { hasText: 'Report' }).click(); await look('report'); await p.evaluate(() => window.SIM.back()); await p.locator('#menu').click(); await look('menu');
  assert.deepEqual([...new Set(found)], []); await finish(p);
});

// Four at a time, so the drawing tests still get enough of the computer. What measures time runs alone, before the rest.
let failed = 0; const began = Date.now();
const work = queue => async () => {
  for (let t = queue.shift(); t; t = queue.shift()) {
    const at = Date.now();
    try { await t.run(); console.log(`ok   ${t.name} (${((Date.now() - at) / 1000).toFixed(1)} s)`); } catch (e) { failed++; console.log(`FAIL ${t.name}\n     ${String(e.message).split('\n').slice(0, 14).join('\n     ').slice(0, 1500)}`); }
  }
};
await work(tests.filter(t => t.alone))(); const rest = tests.filter(t => !t.alone); await Promise.all([1, 2, 3, 4].map(work(rest)));
console.log(`${tests.length - failed} of ${tests.length} pass, ${((Date.now() - began) / 1000).toFixed(0)} s`);
await open.close(); site.close(); process.exit(failed ? 1 : 0);
