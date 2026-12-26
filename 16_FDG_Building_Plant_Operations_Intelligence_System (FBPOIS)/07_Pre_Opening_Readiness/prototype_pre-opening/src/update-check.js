// Register the service worker, poll version.json, and show a toast when
// the server-side version changes. Tapping Update tells the waiting SW
// to take over and reloads; Later just hides the toast until next check.
//
// This is what makes "no re-install, pop-up when there's an update"
// work on the Android home screen: Francis never has to delete the PWA
// to get the new code, because the service worker swaps the shell in
// place when he taps Update.

(function () {
  if (!('serviceWorker' in navigator)) return;

  var LAST_SEEN_KEY = 'fbpois.app-version';
  var POLL_MS = 60 * 1000;
  var seenVersion = null;
  var waitingWorker = null;

  navigator.serviceWorker.register('service-worker.js').then(function (reg) {
    // Ask the SW for its registration state.
    if (reg.waiting) waitingWorker = reg.waiting;
    reg.addEventListener('updatefound', function () {
      var sw = reg.installing;
      if (!sw) return;
      sw.addEventListener('statechange', function () {
        if (sw.state === 'installed' && navigator.serviceWorker.controller) {
          waitingWorker = sw;
          showUpdateToast('new shell');
        }
      });
    });
    // First check immediately; then poll.
    check();
    setInterval(function () { reg.update(); check(); }, POLL_MS);
  }).catch(function (err) {
    console.warn('[fbpois] service worker registration failed', err);
  });

  navigator.serviceWorker.addEventListener('controllerchange', function () {
    // After skipWaiting + claim, reload so the new assets are live.
    if (window.__fbpoisReloading) return;
    window.__fbpoisReloading = true;
    location.reload();
  });

  function check() {
    fetch('version.json?t=' + Date.now(), { cache: 'no-store' })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        if (!data || !data.version) return;
        if (!seenVersion) {
          // First time this session. Seed from localStorage, fall back to data.
          seenVersion = localStorage.getItem(LAST_SEEN_KEY) || data.version;
          if (!localStorage.getItem(LAST_SEEN_KEY)) {
            localStorage.setItem(LAST_SEEN_KEY, data.version);
          }
        }
        if (data.version !== seenVersion) {
          showUpdateToast(data.version);
        }
      })
      .catch(function () { /* offline is fine */ });
  }

  function showUpdateToast(label) {
    if (document.querySelector('.app-update-toast')) return;
    var toast = document.createElement('div');
    toast.className = 'app-update-toast';
    toast.innerHTML =
      '<span><b>Update available</b><br><small>' + escapeHtml(String(label || '')) + '</small></span>' +
      '<button class="app-update-later" type="button">Later</button>' +
      '<button class="app-update-now" type="button">Update</button>';
    document.body.appendChild(toast);
    requestAnimationFrame(function () { toast.classList.add('show'); });

    toast.querySelector('.app-update-later').addEventListener('click', function () {
      toast.classList.remove('show');
      setTimeout(function () { toast.remove(); }, 300);
    });
    toast.querySelector('.app-update-now').addEventListener('click', function () {
      if (waitingWorker) waitingWorker.postMessage('skipWaiting');
      // Also stamp the new version so the poll loop stops re-asking.
      fetch('version.json?t=' + Date.now(), { cache: 'no-store' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) { if (d && d.version) localStorage.setItem(LAST_SEEN_KEY, d.version); })
        .finally(function () {
          if (!waitingWorker) {
            // No new SW waiting (just a version.json bump) — just reload.
            window.__fbpoisReloading = true;
            location.reload();
          }
        });
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];
    });
  }
})();
