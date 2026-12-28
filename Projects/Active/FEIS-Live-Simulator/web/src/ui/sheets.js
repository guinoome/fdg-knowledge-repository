// Panels that slide over the screen. The phone's back button closes the top one first.
import { h, icon } from './dom.js';

export function createSheets() {
  const open = [];
  function show(title, content, { foot, small = false } = {}) {
    const id = `sheet-${open.length}`, close = () => { dialog.close(); gone(); };
    const dialog = h('dialog', { class: `sheet${small ? ' small-sheet' : ''}`, 'aria-labelledby': id }, h('div', { class: 'inner' },
      h('div', { class: 'sheet-head' }, h('h2', { id }, title), h('button', { type: 'button', class: 'round', 'aria-label': 'Close', onclick: close }, icon('close'))), h('div', { class: 'content' }, content), foot && h('div', { class: 'foot' }, foot)));
    const from = document.activeElement;
    dialog.addEventListener('click', e => { if (e.target === dialog) close(); });
    // Gone at once, so a quick second press of the back button is not lost on a panel that is already closed.
    const gone = () => { const at = open.indexOf(sheet); if (at < 0) return; open.splice(at, 1); dialog.remove(); if (from?.isConnected) from.focus({ preventScroll: true }); };
    dialog.addEventListener('close', gone);
    const sheet = { dialog, close };
    document.body.append(dialog); dialog.showModal(); open.push(sheet);
    return sheet;
  }
  return { show, back() { if (!open.length) return false; open[open.length - 1].close(); return true; }, get count() { return open.length; } };
}

// A short message above the controls, with at most one button.
export function createToast() {
  const text = h('span'), button = h('button', { type: 'button', class: 'plain', hidden: true }), el = h('div', { class: 'toast', role: 'status', hidden: true }, text, button);
  let timer = 0;
  const hide = () => { clearTimeout(timer); el.hidden = true; };
  return {
    el, hide,
    show(message, action) {
      text.textContent = message; button.hidden = !action; button.textContent = action?.label ?? ''; button.onclick = () => { hide(); action.run(); };
      el.hidden = false; clearTimeout(timer); timer = setTimeout(hide, action ? 9000 : 6000);
    },
  };
}
