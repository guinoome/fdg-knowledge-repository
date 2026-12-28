// Work kept on this phone only. Nothing here talks to a network.
import { SYSTEMS, SIZES, sample } from '../engine/model.js';

const NOW = 'feis-sim:now', WORK = 'feis-sim:work', DAMAGED = 'feis-sim:damaged', WORK_DAMAGED = 'feis-sim:work-damaged', VERSION = 1;
const NOT_SAVED = 'Not saved: this phone\u2019s storage is full or switched off. Your work stays on screen until you close the app.';

const own = (object, key) => Object.prototype.hasOwnProperty.call(object, key);

// Reads saved work without trusting it. null when it is not work at all.
function revive(state) {
  if (!state || typeof state !== 'object' || !own(SYSTEMS, state.system) || !state.values || typeof state.values !== 'object') return null;
  const clean = sample(state.system);
  let repaired = 0;
  for (const id of Object.keys(clean.values)) {
    const v = state.values[id];
    if (typeof v === 'number' || (typeof v === 'string' && v.length <= 40)) clean.values[id] = v; else repaired++;
  }
  clean.size = SIZES.find(s => s.bore === clean.values.bore)?.dn ?? null;
  const given = Array.isArray(state.own) ? state.own : [];
  clean.own = given.filter(id => own(clean.values, id) && ['number', 'string'].includes(typeof state.values[id]));
  return { state: clean, repaired };
}

export function createStore(box, clock = Date.now) {
  const read = key => { try { return box.getItem(key); } catch { return null; } };
  const write = (key, value) => { try { box.setItem(key, value); return true; } catch { return false; } };
  const parse = text => { try { return JSON.parse(text); } catch { return undefined; } };
  const good = w => w && typeof w === 'object' && typeof w.id === 'string' && typeof w.name === 'string' && revive(w.state);
  // What can be read of the saved work, and the text itself when some of it cannot.
  const load = () => { const text = read(WORK) ?? '[]', list = parse(text), items = Array.isArray(list) ? list.filter(good) : []; return { items, damaged: Array.isArray(list) && items.length === list.length ? null : text }; };
  const all = () => load().items;
  // Work that cannot be read is copied before anything is written over it. No copy, no writing.
  const writeWork = items => {
    const { damaged } = load();
    if (damaged !== null && !write(WORK_DAMAGED, [read(WORK_DAMAGED), damaged].filter(Boolean).join('\n'))) return false;
    return write(WORK, JSON.stringify(items));
  };
  const repairedMessage = (n, where = 'your saved work') => (n ? `${n} ${n === 1 ? 'value was' : 'values were'} missing or damaged in ${where} and now ${n === 1 ? 'shows' : 'show'} the sample.` : undefined);

  const kept = {};

  return {
    // The last work, or the last work in one system. Anything unreadable becomes the sample, and says so.
    recall(system) {
      if (system) return { state: kept[system] ?? sample(system) };
      const text = read(NOW);
      if (text === null) return { state: sample('tank') };
      const saved = parse(text), newer = saved?.v > VERSION, states = saved?.v === VERSION && saved.states && typeof saved.states === 'object' ? saved.states : {};
      const lost = [], said = [];
      for (const id of Object.keys(SYSTEMS)) {
        if (!own(states, id)) continue;
        const found = states[id] && revive({ ...states[id], system: id });
        if (!found) { lost.push(SYSTEMS[id].name); continue; }
        kept[id] = found.state;
        if (found.repaired) said.push(repairedMessage(found.repaired, id === saved.system ? undefined : `your numbers for ${SYSTEMS[id].name}`));
      }
      const state = own(SYSTEMS, saved?.system) ? kept[saved.system] : null;
      if (state && !lost.length && !said.length) return { state };
      const copied = write(DAMAGED, text), copy = copied ? ' The damaged copy was kept.' : '';
      if (state) return { state, message: [lost.length && `Your numbers for ${lost.join(' and ')} could not be read, so the sample is shown there.${copy}`, ...said].filter(Boolean).join(' ') };
      return { state: sample('tank'), message: newer ? `Your last work was made by a newer version of this app, so this is the sample.${copied ? ' A copy was kept.' : ''}` : `Your last work could not be read, so this is the sample.${copy}` };
    },
    keep(state) {
      kept[state.system] = state;
      return write(NOW, JSON.stringify({ v: VERSION, system: state.system, states: kept })) ? { ok: true } : { ok: false, message: NOT_SAVED };
    },
    list: () => all().sort((a, b) => b.at - a.at).map(({ id, name, at, state }) => ({ id, name, at, system: state.system })),
    // Says when some of the saved work cannot be read. Empty when all is well.
    trouble: () => (load().damaged === null ? '' : 'Some of your saved work could not be read, so it is not in this list. A copy of it is kept when you save or delete something.'),
    save(name, state) {
      const title = String(name).trim().slice(0, 60);
      if (!title) return { ok: false, message: 'Give your work a name first.' };
      const list = all(), old = list.find(w => w.name.toLowerCase() === title.toLowerCase()), at = Math.max(clock(), ...list.map(w => w.at + 1));
      const item = { id: old?.id ?? `w${at.toString(36)}`, name: title, at, state };
      return writeWork([...list.filter(w => w !== old), item]) ? { ok: true, id: item.id, name: title, replaced: old ?? null } : { ok: false, message: NOT_SAVED };
    },
    open(id) { const found = revive(all().find(w => w.id === id)?.state); return found && { state: found.state, message: repairedMessage(found.repaired) }; },
    remove(id) { const list = all(), gone = list.find(w => w.id === id); return gone && writeWork(list.filter(w => w !== gone)) ? gone : null; },
    // Brings back what was deleted, or what a newer save took the place of.
    restore(item) { return writeWork([...all().filter(w => w.id !== item.id), item]); },
  };
}
