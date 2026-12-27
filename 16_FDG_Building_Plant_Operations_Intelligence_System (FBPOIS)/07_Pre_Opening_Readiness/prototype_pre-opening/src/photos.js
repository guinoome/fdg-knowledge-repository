// Photos. Capture → shrink to 1,280 px on the long side → store as a
// blob in IndexedDB → return the photo id. The record then only carries
// that id, not the image data, so saving one item does not rewrite every
// other photo. Cancelling the camera returns null and nothing is saved.
//
// Rendering: <img> tags are built with PHOTOS.imgEl(id) or set via
// setImgSrc(img, id); both resolve the blob URL on the next tick.
// A short cache of blob URLs saves the trip when the same photo is on
// screen twice.

window.PHOTOS = (function () {
  var urls = {};   // photoId → object URL
  var pending = {};// photoId → Promise<url>

  function nextId() {
    return 'p-' + (window.DB && window.DB.now ? window.DB.now() : Date.now()).toString(36) +
           '-' + Math.floor(Math.random() * 1e9).toString(36);
  }

  // Shrink a File or Blob to a JPEG blob at W=1280 on the long side,
  // quality 0.8. Returns a Promise<Blob>.
  function shrink(file) {
    return new Promise(function (resolve, reject) {
      var reader = new FileReader();
      reader.onerror = function () { reject(new Error('read failed')); };
      reader.onload = function () {
        var img = new Image();
        img.onload = function () {
          var W = 1280;
          var scale = Math.min(1, W / Math.max(img.width, img.height));
          var w = Math.max(1, Math.round(img.width * scale));
          var h = Math.max(1, Math.round(img.height * scale));
          var c = document.createElement('canvas'); c.width = w; c.height = h;
          c.getContext('2d').drawImage(img, 0, 0, w, h);
          if (c.toBlob) {
            c.toBlob(function (b) { if (b) resolve(b); else reject(new Error('toBlob')); }, 'image/jpeg', 0.8);
          } else {
            // Older WebView without toBlob — fall back to data URL.
            try {
              var du = c.toDataURL('image/jpeg', 0.8);
              fetch(du).then(function (r) { return r.blob(); }).then(resolve, reject);
            } catch (e) { reject(e); }
          }
        };
        img.onerror = function () { reject(new Error('image load')); };
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    });
  }

  // Prompt the camera. cb(photoId|null). A cancel returns null, nothing
  // is written. A write error also returns null and fires the save-failed
  // signal so the UI shows "Not saved…".
  function capture(cb) {
    var inp = document.createElement('input');
    inp.type = 'file';
    inp.accept = 'image/*';
    inp.capture = 'environment';
    inp.onchange = function () {
      var file = inp.files && inp.files[0];
      if (!file) return cb(null);
      shrink(file).then(function (blob) {
        var id = nextId();
        return window.STORE.put('photos', { id: id, blob: blob, at: new Date().toISOString() })
          .then(function () { cb(id); });
      }, function (err) {
        console.warn('shrink failed', err);
        cb(null);
      }).catch(function (err) {
        console.warn('photo save failed', err);
        if (window.DB && window.DB.markSaveFailed) window.DB.markSaveFailed(err);
        cb(null);
      });
    };
    inp.click();
  }

  // Resolve a stored id to an object URL. Also understands an inline
  // data URL (legacy records before stage 1 migration). Returns
  // Promise<url|null>.
  function urlFor(ref) {
    if (!ref) return Promise.resolve(null);
    if (typeof ref !== 'string') return Promise.resolve(null);
    if (ref.indexOf('data:') === 0) return Promise.resolve(ref);
    if (ref === 'stub.png') return Promise.resolve(null);
    if (urls[ref]) return Promise.resolve(urls[ref]);
    if (pending[ref]) return pending[ref];
    pending[ref] = window.STORE.get('photos', ref).then(function (p) {
      delete pending[ref];
      if (!p || !p.blob) return null;
      urls[ref] = URL.createObjectURL(p.blob);
      return urls[ref];
    }, function () { delete pending[ref]; return null; });
    return pending[ref];
  }

  // Build an <img> element that fills its src asynchronously.
  function imgEl(ref, alt) {
    var img = document.createElement('img');
    img.alt = alt || '';
    setImgSrc(img, ref);
    return img;
  }

  // Fill an existing <img> tag's src. Marks it with data-photo so a
  // re-render can find it and update again.
  function setImgSrc(img, ref) {
    if (!img) return;
    img.dataset.photo = ref || '';
    if (!ref) { img.removeAttribute('src'); return; }
    urlFor(ref).then(function (u) {
      if (u && img.dataset.photo === ref) img.src = u;
    });
  }

  // Resolve every <img data-photo> in the rendered screen. Called after
  // each render so a photo id written straight into the HTML (without a
  // JS reference) is still shown.
  function resolveAll(root) {
    var list = (root || document).querySelectorAll('img[data-photo]');
    for (var i = 0; i < list.length; i++) {
      var ref = list[i].dataset.photo;
      if (ref && !list[i].src) setImgSrc(list[i], ref);
    }
  }

  // For the migration path in db.js.
  function putDataUrl(id, dataUrl) {
    return fetch(dataUrl).then(function (r) { return r.blob(); })
      .then(function (blob) { return window.STORE.put('photos', { id: id, blob: blob, at: new Date().toISOString() }); });
  }

  // For tests only: wipe the cache so stale URLs are not reused after a
  // store clear.
  function forget() {
    Object.keys(urls).forEach(function (k) { try { URL.revokeObjectURL(urls[k]); } catch (e) {} delete urls[k]; });
  }

  return {
    capture: capture, shrink: shrink, urlFor: urlFor, imgEl: imgEl,
    setImgSrc: setImgSrc, resolveAll: resolveAll, nextId: nextId,
    putDataUrl: putDataUrl, forget: forget
  };
})();
