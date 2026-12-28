import test from 'node:test';
import assert from 'node:assert/strict';
import { sample, change, solve } from '../web/src/engine/model.js';
import { createStore } from '../web/src/ui/store.js';

const memory = (start = {}) => { const m = new Map(Object.entries(start)); return { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k), m }; };
const full = () => ({ getItem: () => null, setItem: () => { throw new DOMException('full', 'QuotaExceededError'); }, removeItem() {} });
const blocked = () => ({ get getItem() { throw new Error('blocked'); } });
const work = change(sample('tank'), { size: 50, lift: '15', npshNeeded: 2.5 });

test('work comes back exactly as it was left', () => {
  const box = memory(), store = createStore(box);
  assert.equal(store.keep(work).ok, true);
  const back = createStore(box).recall();
  assert.deepEqual(back.state, work); assert.equal(back.message, undefined);
  assert.equal(solve(back.state).values.flow, solve(work).values.flow);
});

test('first start: the finished sample, and nothing to explain', () => {
  const { state, message } = createStore(memory()).recall();
  assert.deepEqual(state, sample('tank')); assert.equal(message, undefined);
});

test('damaged work opens the sample, says why, and keeps the damaged text', () => {
  for (const bad of ['{"half', 'null', '[]', '{"v":1,"system":"steam","states":{}}', '{"v":1,"system":"tank","states":{"tank":{"values":7}}}', '"text"', '{"v":1}', '{"v":1,"system":"constructor","states":{}}', '{"v":1,"system":"__proto__","states":{"__proto__":{}}}']) {
    const box = memory({ 'feis-sim:now': bad }), { state, message } = createStore(box).recall();
    assert.deepEqual(state, sample('tank'), bad); assert.match(message, /could not be read/, bad);
    assert.equal(box.m.get('feis-sim:damaged'), bad);
  }
});

test('odd values inside good work are repaired and said, not trusted', () => {
  const state = structuredClone(work); state.values.lift = { a: 1 }; state.values.hacked = '<b>'; delete state.values.temp; state.size = 41; state.own.push('hacked', 5);
  const box = memory({ 'feis-sim:now': JSON.stringify({ v: 1, system: 'tank', states: { tank: state } }) }), back = createStore(box).recall();
  assert.equal(back.state.values.lift, 13); assert.equal(back.state.values.temp, 28); assert.equal(back.state.values.hacked, undefined); assert.equal(back.state.size, 50);
  assert.deepEqual(back.state.own, ['npshNeeded']); assert.match(back.message, /2 values/);
});

test('work from a newer app is not guessed at', () => {
  const text = JSON.stringify({ v: 2, system: 'tank', states: { tank: work } }), box = memory({ 'feis-sim:now': text }), { state, message } = createStore(box).recall();
  assert.deepEqual(state, sample('tank')); assert.match(message, /newer version/); assert.equal(box.m.get('feis-sim:damaged'), text);
});

test('each system keeps its own numbers', () => {
  const box = memory(), store = createStore(box), tap = change(sample('tap'), { demand: 0.9 });
  store.keep(work); store.keep(tap);
  assert.deepEqual(store.recall().state, tap); assert.deepEqual(store.recall('tank').state, work); assert.deepEqual(store.recall('loop').state, sample('loop'));
  const later = createStore(box); assert.deepEqual(later.recall().state, tap); assert.deepEqual(later.recall('tank').state, work);
});

test('a full or blocked memory is reported, and the app goes on', () => {
  assert.match(createStore(full()).keep(work).message, /not saved/i); assert.match(createStore(full()).save('A', work).message, /not saved/i);
  const none = createStore(blocked()); assert.deepEqual(none.recall().state, sample('tank')); assert.equal(none.keep(work).ok, false); assert.deepEqual(none.list(), []);
  assert.equal(createStore(undefined).keep(work).ok, false);
});

test('saved work: name it, list it, open it, replace it, remove it, bring it back', () => {
  const box = memory(), store = createStore(box, () => 1000);
  const one = store.save('  House in town  ', work); assert.equal(one.ok, true);
  store.save('Second', sample('loop'));
  assert.deepEqual(store.list().map(w => w.name), ['Second', 'House in town']);
  assert.deepEqual(store.open(one.id).state, work);
  assert.ok(store.save('House in town', sample('tap')).replaced); assert.equal(store.list().length, 2); assert.equal(store.open(one.id).state.system, 'tap');
  const gone = store.remove(one.id); assert.equal(store.list().length, 1); store.restore(gone); assert.equal(store.list().length, 2);
  assert.match(store.save('   ', work).message, /name/i); assert.equal(store.save('x'.repeat(200), work).name.length, 60);
});

test('damage in a system that was not open last is said too, and a copy is kept', () => {
  const broken = JSON.stringify({ v: 1, system: 'tank', states: { tank: work, tap: { values: 7 } } }), box = memory({ 'feis-sim:now': broken }), store = createStore(box), { state, message } = store.recall();
  assert.deepEqual(state, work); assert.match(message, /Top tap.*could not be read/); assert.doesNotMatch(message, /Roof tank|Chilled/); assert.equal(box.m.get('feis-sim:damaged'), broken);
  const odd = structuredClone(sample('loop')); odd.values.length = null;
  assert.match(createStore(memory({ 'feis-sim:now': JSON.stringify({ v: 1, system: 'tank', states: { tank: work, loop: odd } }) })).recall().message, /1 value .*Chilled water/);
  const stuck = { getItem: () => '{"half', setItem: () => { throw new Error('full'); } }; assert.doesNotMatch(createStore(stuck).recall().message, /copy was kept/);
});

test('saved work that cannot be read is said, and never overwritten without a copy', () => {
  const good = { id: 'a', name: 'Good', at: 5, state: work };
  for (const text of ['{{', '7', JSON.stringify([{ id: 1 }, good])]) for (const act of [s => s.save('New', work).ok, s => s.restore({ ...good, id: 'b' }), s => s.remove('a')]) {
    const box = memory({ 'feis-sim:work': text }), store = createStore(box); assert.match(store.trouble(), /could not be read/, text);
    if (!act(store)) { assert.equal(box.m.get('feis-sim:work'), text); continue; }
    assert.ok(box.m.get('feis-sim:work-damaged').includes(text), `${text}: no copy`); assert.equal(store.trouble(), '');
  }
  const twice = memory({ 'feis-sim:work': '{{' }); createStore(twice).save('A', work); twice.setItem('feis-sim:work', '[['); createStore(twice).save('B', work); assert.ok(['{{', '[['].every(t => twice.m.get('feis-sim:work-damaged').includes(t)), 'the second damage wiped out the first copy');
  const box = memory({ 'feis-sim:work': '{{' }), set = box.setItem; box.setItem = (k, v) => { if (k.endsWith('damaged')) throw new Error('full'); set(k, v); };
  assert.equal(createStore(box).save('New', work).ok, false); assert.equal(box.m.get('feis-sim:work'), '{{', 'overwritten although no copy could be made');
  assert.equal(createStore(memory()).trouble(), ''); assert.equal(createStore(memory({ 'feis-sim:work': JSON.stringify([good]) })).trouble(), '');
});

test('what a new save replaces can be brought back', () => {
  const store = createStore(memory(), () => 1000), first = store.save('House', work); assert.equal(first.replaced, null);
  const second = store.save('house', sample('tap')); assert.equal(second.replaced.name, 'House'); assert.deepEqual(second.replaced.state, work);
  store.restore(second.replaced); assert.equal(store.list().length, 1); assert.deepEqual(store.open(first.id).state, work);
});

test('a damaged list does not lose the rest of the app', () => {
  const store = createStore(memory({ 'feis-sim:work': '[{"id":1},7,null,{"id":"a","name":"Good","at":5,"state":' + JSON.stringify(work) + '}]' }));
  assert.deepEqual(store.list().map(w => w.name), ['Good']);
  assert.deepEqual(createStore(memory({ 'feis-sim:work': '{{' })).list(), []);
});
