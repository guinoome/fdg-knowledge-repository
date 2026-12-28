// Builds the page without markup strings, so text typed by a person can never become markup.
const clean = list => list.flat(Infinity).filter(c => c !== null && c !== undefined && c !== false && c !== '');

export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
    else el.setAttribute(key, value === true ? '' : value);
  }
  el.append(...clean(children));
  return el;
}

export function fill(el, ...children) { el.textContent = ''; el.append(...clean(children)); return el; }

// Writes only what changed, so a screen reader does not repeat itself while a slider moves.
export function say(el, text) { if (el.textContent !== text) el.textContent = text; }

const line = d => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`;
const white = (d, w = 2.6) => `<path d="${d}" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const ICONS = {
  within: `<circle cx="12" cy="12" r="11" fill="#15803D"/>${white('M6.5 12.5l3.7 3.7 7.3-7.6')}`,
  over: `<path d="M7.5 1h9L23 7.5v9L16.500 23h-9L1 16.500v-9z" fill="#B91C1C"/>${white('M12 6.200v7.200', 2.8)}<circle cx="12" cy="17.300" r="1.700" fill="#fff"/>`,
  missing: `<circle cx="12" cy="12" r="11" fill="#8A4B08"/>${white('M8.700 9.300a3.300 3.300 0 1 1 4.700 3c-.9.500-1.400 1-1.400 2.100', 2.3)}<circle cx="12" cy="17.800" r="1.500" fill="#fff"/>`,
  wrong: `<path d="M12 1.500L23 21.500H1z" fill="#8A4B08" stroke="#8A4B08" stroke-width="1.500" stroke-linejoin="round"/>${white('M12 9v5.500', 2.5)}<circle cx="12" cy="18.300" r="1.500" fill="#fff"/>`,
  still: `<circle cx="12" cy="12" r="11" fill="#475569"/>${white('M9 8v8M15 8v8')}`,
  menu: '<circle cx="12" cy="5" r="2" fill="currentColor"/><circle cx="12" cy="12" r="2" fill="currentColor"/><circle cx="12" cy="19" r="2" fill="currentColor"/>',
  close: line('M6 6l12 12M18 6L6 18'), minus: line('M6 12h12'), plus: line('M12 6v12M6 12h12'), pause: line('M9 6v12M15 6v12'), play: line('M8 5.500l10 6.500-10 6.500z'),
  home: line('M12 3l8 4.500v9L12 21l-8-4.500v-9zM12 12l8-4.500M12 12v9M12 12L4 7.500'), bin: line('M5 7h14M10 7V4.500h4V7M7 7l1 13h8l1-13'),
  share: line('M12 15V4M8 7.500L12 3.500l4 4M5 12v8h14v-8'), print: line('M7 9V3.500h10V9M7 17H4V9h16v8h-3M7 14h10v6.500H7z'), folder: line('M3.500 6.500h6l2 2.500h9v10h-17z'),
  steps: line('M9.500 6H20M9.500 12H20M9.500 18H20M4 6h1M4 12h1M4 18h1'), info: `${line('M12 11v6')}<circle cx="12" cy="7.500" r="1.300" fill="currentColor"/>${line('M12 2.500a9.500 9.500 0 1 0 0 19a9.500 9.500 0 0 0 0-19z')}`,
  again: line('M4.500 12a7.500 7.500 0 1 0 2.300-5.400M7 3v4h4'), go: line('M9 6l6 6-6 6'), turn: line('M7 8l-4 4 4 4M17 8l4 4-4 4M3 12h18'), report: line('M6 3h8l4 4v14H6zM9 12h6M9 16h6M14 3v4h4'),
};

// Is there an on-screen keyboard to make room for? Always in the phone app: some phones report no touch screen as their main pointer.
export const onPhone = Boolean(window.FEISNative) || matchMedia('(pointer: coarse)').matches;

export function icon(name, more = '') {
  const holder = document.createElement('template');
  holder.innerHTML = `<svg class="icon ${more}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${ICONS[name]}</svg>`;
  return holder.content.firstChild;
}
