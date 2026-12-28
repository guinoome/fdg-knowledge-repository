// Work kept on this phone only. Nothing here talks to a network.
import { SYSTEMS, SIZES, sample } from '../engine/model.js';

const NOW = 'feis-sim:now', WORK = 'feis-sim:work', DAMAGED = 'feis-sim:damaged', VERSION = 1;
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
  const all = () => { const list = parse(read(WORK) ?? '[]'); return Array.isArray(list) ? list.filter(good) : []; };
  const repairedMessage = n => (n ? `${n} ${n === 1 ? 'value was' : 'values were'} missing or damaged in your saved work and now ${n === 1 ? 'shows' : 'show'} the sample.` : undefined);

  const kept = {};

  return {
    // The last work, or the last work in one system. Anything unreadable becomes the sample, and says so.
    recall(system) {
      if (system) return { state: kept[system] ?? sample(system) };
      const text = read(NOW);
      if (text === null) return { state: sample('tank') };
      const saved = parse(text), newer = saved?.v > VERSION, states = saved?.v === VERSION && saved.states && typeof saved.states === 'object' ? saved.states : {};
      let message;
      for (const id of Object.keys(SYSTEMS)) {
        const found = states[id] && revive({ ...states[id], system: id });
        if (!found) continue;
        kept[id] = found.state;
        if (id === saved.system) message = repairedMessage(found.repaired);
      }
      const state = own(SYSTEMS, saved?.system) ? kept[saved.system] : null;
      if (state) return message ? { state, message } : { state };
      write(DAMAGED, text);
      return { state: sample('tank'), message: newer ? 'Your last work was made by a newer version of this app, so this is the sample. A copy was kept.' : 'Your last work could not be read, so this is the sample. The damaged copy was kept.' };
    },
    keep(state) {
      kept[state.system] = state;
      return write(NOW, JSON.stringify({ v: VERSION, system: state.system, states: kept })) ? { ok: true } : { ok: false, message: NOT_SAVED };
    },
    list: () => all().sort((a, b) => b.at - a.at).map(({ id, name, at, state }) => ({ id, name, at, system: state.system })),
    save(name, state) {
      const title = String(name).trim().slice(0, 60);
      if (!title) return { ok: false, message: 'Give your work a name first.' };
      const list = all(), old = list.find(w => w.name.toLowerCase() === title.toLowerCase()), at = Math.max(clock(), ...list.map(w => w.at + 1));
      const item = { id: old?.id ?? `w${at.toString(36)}`, name: title, at, state };
      return write(WORK, JSON.stringify([...list.filter(w => w !== old), item])) ? { ok: true, id: item.id, name: title, replaced: Boolean(old) } : { ok: false, message: NOT_SAVED };
    },
    open(id) { const found = revive(all().find(w => w.id === id)?.state); return found && { state: found.state, message: repairedMessage(found.repaired) }; },
    remove(id) { const list = all(), gone = list.find(w => w.id === id); return write(WORK, JSON.stringify(list.filter(w => w !== gone))) ? gone : null; },
    restore(item) { return write(WORK, JSON.stringify([...all(), item])); },
  };
}
