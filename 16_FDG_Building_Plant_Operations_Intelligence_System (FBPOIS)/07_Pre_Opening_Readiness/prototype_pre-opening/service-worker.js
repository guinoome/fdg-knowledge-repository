// FBPOIS prototype service worker — gives the PWA offline support and
// drives the "new version available" pop-up on the phone.
//
// How updates reach the device:
//  1. The page periodically fetches version.json (network-first).
//  2. When the number there changes, src/update-check.js shows a toast
//     with Update / Later buttons.
//  3. Update tells this worker to skipWaiting, then reloads; the fresh
//     assets come down on the next fetch.
//
// Bump CACHE_VERSION whenever the shell files (index.html, styles.css,
// src/*.js) change so stale entries cannot keep running. version.json
// itself is enough to trigger the pop-up, but CACHE_VERSION is what
// actually drops the old cache.

const CACHE_VERSION = 'fbpois-shell-5';
const PRECACHE = [
  './',
  './index.html',
  './styles.css',
  './manifest.webmanifest',
  './version.json',
  './src/property.js',
  './src/seed.js',
  './src/db.js',
  './src/moves.js',
  './src/access.js',
  './src/gates.js',
  './src/building.js',
  './src/screens.js',
  './src/app.js',
  './src/update-check.js',
  './icons/icon-192.svg',
  './icons/icon-512.svg',
  './icons/icon-maskable-512.svg'
];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE_VERSION)
      .then(function (c) { return c.addAll(PRECACHE).catch(function () { /* ignore 404s on dev */ }); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE_VERSION; })
                            .map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  // Only handle same-origin requests. Leave third parties alone.
  if (url.origin !== self.location.origin) return;

  // version.json is network-first so the update check is always fresh.
  if (/\/version\.json(\?|$)/.test(url.pathname)) {
    e.respondWith(
      fetch(req, { cache: 'no-store' })
        .then(function (res) {
          var copy = res.clone();
          caches.open(CACHE_VERSION).then(function (c) { c.put(req, copy); });
          return res;
        })
        .catch(function () { return caches.match(req); })
    );
    return;
  }

  // Stale-while-revalidate for everything else.
  e.respondWith(
    caches.match(req).then(function (cached) {
      var fetched = fetch(req).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(CACHE_VERSION).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () { return cached; });
      return cached || fetched;
    })
  );
});

self.addEventListener('message', function (e) {
  if (e.data === 'skipWaiting') self.skipWaiting();
});
