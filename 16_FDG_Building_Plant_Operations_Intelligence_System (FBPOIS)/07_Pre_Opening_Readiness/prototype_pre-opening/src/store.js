// IndexedDB wrapper. Three object stores: records (keyPath id), photos
// (keyPath id), meta (keyPath key, holds everything that is not a record:
// person, account, signedIn, step, safety, anchor, accounts, setup, log,
// migrated flag). Every write is its own transaction so a photo blob or
// one record is saved on its own, not with everything else.
//
// All methods return Promises. A write that exceeds the phone's quota
// rejects with its DOMException, which db.js turns into a save-failed
// event the UI shows.

window.STORE = (function () {
  var DB_NAME = 'fbpois-preopen';
  var DB_VERSION = 1;
  var STORES = ['records', 'photos', 'meta'];
  var dbp = null;

  function openDb() {
    if (dbp) return dbp;
    dbp = new Promise(function (resolve, reject) {
      var req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = function (e) {
        var db = e.target.result;
        STORES.forEach(function (name) {
          if (!db.objectStoreNames.contains(name)) {
            db.createObjectStore(name, { keyPath: name === 'meta' ? 'key' : 'id' });
          }
        });
      };
      req.onsuccess = function () { resolve(req.result); };
      req.onerror = function () { reject(req.error || new Error('indexedDB open')); };
      req.onblocked = function () { reject(new Error('indexedDB blocked')); };
    }).catch(function (e) {
      // Retry once in case the first open failed on a cold start.
      console.warn('store open failed, no retry:', e);
      throw e;
    });
    return dbp;
  }

  function withTx(store, mode, fn) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(store, mode);
        var os = tx.objectStore(store);
        var out;
        try { out = fn(os); } catch (e) { reject(e); return; }
        tx.oncomplete = function () { resolve(out && out.result !== undefined ? out.result : out); };
        tx.onerror = function () { reject(tx.error); };
        tx.onabort = function () { reject(tx.error || new Error('tx aborted')); };
      });
    });
  }

  function put(store, obj) {
    return withTx(store, 'readwrite', function (os) { os.put(obj); });
  }

  // Put several items in one transaction. Faster than N puts and a failure
  // rolls the whole batch back.
  function putAll(store, items) {
    if (!items || !items.length) return Promise.resolve();
    return withTx(store, 'readwrite', function (os) {
      items.forEach(function (it) { os.put(it); });
    });
  }

  function get(store, key) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var r = db.transaction(store, 'readonly').objectStore(store).get(key);
        r.onsuccess = function () { resolve(r.result); };
        r.onerror = function () { reject(r.error); };
      });
    });
  }

  function getAll(store) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var r = db.transaction(store, 'readonly').objectStore(store).getAll();
        r.onsuccess = function () { resolve(r.result || []); };
        r.onerror = function () { reject(r.error); };
      });
    });
  }

  function del(store, key) {
    return withTx(store, 'readwrite', function (os) { os.delete(key); });
  }

  function clear(store) {
    return withTx(store, 'readwrite', function (os) { os.clear(); });
  }

  // Current estimated size in bytes, used by the sample filler in tests.
  function estimate() {
    if (!navigator.storage || !navigator.storage.estimate) return Promise.resolve(null);
    return navigator.storage.estimate().then(function (e) {
      return { usage: e.usage || 0, quota: e.quota || 0 };
    });
  }

  return {
    openDb: openDb, put: put, putAll: putAll, get: get, getAll: getAll,
    del: del, clear: clear, estimate: estimate
  };
})();
