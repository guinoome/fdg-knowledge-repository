// Review comments on the prototype. Each comment is pinned to the screen it was
// written on. Kept apart from the sample data so a reseed never wipes them, and
// outside #app so a re-render never closes the panel mid-sentence.

window.COMMENTS = (function () {
  var KEY = 'fbpois.comments.v1';
  var release = null;

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; }
  }
  function save(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); return true; }
    catch (e) { window.APP.showToast('Phone storage is full. Comment not saved'); return false; }
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function screenName() {
    var h = document.querySelector('#app h1');
    return h ? h.dataset.screen || h.textContent.trim() : 'Screen';
  }
  function versionLine() {
    return release ? 'Version ' + release.version + ' (build ' + release.build + ')' : '';
  }

  function asText(list) {
    return 'FBPOIS prototype comments\n' + versionLine() + '\n\n' + list.map(function (c, i) {
      return (i + 1) + '. [' + c.screen + '] ' + c.text + '\n   ' + c.hash + ' · ' + c.at.slice(0, 16).replace('T', ' ') + ' UTC';
    }).join('\n\n');
  }

  function send() {
    var text = asText(load());
    if (window.FBPOISNative) { window.FBPOISNative.share(text); return; }
    if (navigator.share) { navigator.share({ text: text }).catch(function () {}); return; }
    navigator.clipboard.writeText(text).then(function () { window.APP.showToast('Comments copied'); });
  }

  function close() {
    var p = document.getElementById('comment-panel');
    if (p) p.remove();
  }

  function refreshButton() {
    var n = load().length;
    button.innerHTML = 'Comment' + (n ? '<b>' + n + '</b>' : '');
    redraw('[data-comments]');
  }
  // Only a screen that shows comments or the version is drawn again, so a
  // half-filled form anywhere else is never wiped.
  function redraw(sel) { if (window.APP && document.querySelector('#app ' + sel)) window.APP.render(); }

  function open(draft) {
    close();
    var list = load();
    var panel = document.createElement('div');
    panel.id = 'comment-panel';
    panel.className = 'needs-panel';
    panel.innerHTML =
      '<div class="needs-card" role="dialog" aria-label="Comment on this screen">' +
        '<h3>Comment on “' + esc(screenName()) + '”</h3>' +
        '<textarea class="needs-input cm-text" rows="3" placeholder="What should change here?"></textarea>' +
        '<div class="needs-row"><button class="needs-cancel" data-cm="close">Close</button><button class="needs-ok" data-cm="save">Save comment</button></div>' +
        (list.length
          ? '<h3 class="cm-head">Saved (' + list.length + ')</h3><ul class="cm-list">' + list.map(function (c, i) {
              return '<li><div><b>' + esc(c.screen) + '</b><span>' + esc(c.text) + '</span></div><button data-cm="delete" data-i="' + i + '" aria-label="Delete comment ' + (i + 1) + '">×</button></li>';
            }).join('') + '</ul><button class="needs-ok" data-cm="send">Send all comments</button>'
          : '') +
        '<div class="cm-foot"><span>' + esc(versionLine()) + '</span>' +
          (window.FBPOISNative ? '<button data-cm="check" aria-label="Check for update. ' + esc(versionLine()) + '">Check for update</button>' : '') + '</div>' +
      '</div>';
    document.body.appendChild(panel);
    var box = panel.querySelector('.cm-text');
    box.value = draft || '';

    panel.addEventListener('click', function (e) {
      if (e.target === panel && !box.value.trim()) { close(); return; }
      var b = e.target.closest('[data-cm]');
      if (!b) return;
      var act = b.dataset.cm;
      if (act === 'close') close();
      if (act === 'send') send();
      if (act === 'check') window.FBPOISNative.checkForUpdate();
      if (act === 'save') {
        var text = box.value.trim();
        if (!text) { box.focus(); return; }
        var next = load().concat({ screen: screenName(), hash: location.hash, text: text, at: new Date().toISOString() });
        if (!save(next)) return;
        close(); refreshButton();
        window.APP.showToast('Comment saved');
      }
      if (act === 'delete') {
        var left = load(); left.splice(Number(b.dataset.i), 1); save(left);
        refreshButton(); open(box.value);
      }
    });
  }

  // The Android back button closes an open panel before it leaves the screen.
  function back() {
    var panel = document.querySelector('.needs-panel');
    if (!panel) return false;
    var cancel = panel.querySelector('.needs-cancel');
    if (cancel) cancel.click(); else panel.remove();
    return true;
  }

  var button = document.createElement('button');
  button.className = 'comment-fab';
  button.type = 'button';
  button.addEventListener('click', function () { open(''); });
  document.body.appendChild(button);
  refreshButton();

  fetch('app-bundle.json', { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .then(function (b) { release = b; redraw('[data-release]'); })
    .catch(function () {});

  return { back: back, list: load, send: send, release: function () { return release; } };
})();
