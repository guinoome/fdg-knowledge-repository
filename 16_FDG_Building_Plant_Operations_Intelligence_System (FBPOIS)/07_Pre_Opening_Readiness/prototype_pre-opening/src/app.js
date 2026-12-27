// Router, boot, event wiring. Hash-based. The screen re-renders on every
// state change (DB.onChange) and route change (hashchange).

(function () {
  const root = document.getElementById('app');
  const toast = document.getElementById('toast');

  let currentRoute = { name: 'building' };

  function parseHash() {
    var h = (location.hash || '#!building').replace(/^#!?/, '');
    var parts = h.split('/');
    if (parts[0] === 'login')    return { name: 'login' };
    if (parts[0] === 'building' || parts[0] === '') return { name: 'building' };
    if (parts[0] === 'position') return { name: 'position' };
    if (parts[0] === 'home')     return { name: 'home', position: parts[1] };
    if (parts[0] === 'person')   return { name: 'person', position: 'app-owner', id: parts[1] };
    if (parts[0] === 'folder')   return { name: 'folder', position: parts[1], folder: parts[2] };
    if (parts[0] === 'record')   return { name: 'record', id: parts[1], position: parts[2], folder: parts[3] };
    if (parts[0] === 'report')   return { name: 'report', position: parts[1] };
    if (parts[0] === 'floors')   return { name: 'floors', position: parts[1] };
    if (parts[0] === 'punchlist')return { name: 'punchlist', id: parts[1], position: parts[2], folder: parts[3] };
    return { name: 'building' };
  }

  function go(route) {
    var h = '#!';
    if (route.name === 'login') h += 'login';
    else if (route.name === 'building') h += 'building';
    else if (route.name === 'position') h += 'position';
    else if (route.name === 'home') h += 'home/' + route.position;
    else if (route.name === 'person') h += 'person/' + route.id;
    else if (route.name === 'folder') h += 'folder/' + route.position + '/' + route.folder;
    else if (route.name === 'record') h += 'record/' + route.id + '/' + (route.position || '') + '/' + (route.folder || '');
    else if (route.name === 'report') h += 'report/' + (route.position || '');
    else if (route.name === 'floors') h += 'floors/' + (route.position || '');
    else if (route.name === 'punchlist') h += 'punchlist/' + route.id + '/' + (route.position || '') + '/' + (route.folder || '');
    if (location.hash !== h) location.hash = h; else render();
  }

  // The App Owner can walk through anyone's screens. The address decides whose:
  // a position's screen opens as someone in that position, the rest as the owner.
  function lookAs(route) {
    var me = window.DB.account();
    if (route.name === 'login' || !window.ACCESS.runsApp(me)) return;
    var want = route.position || 'app-owner';
    if (window.DB.person().position === want) return;
    var who = window.SCREENS.personIn(want) || me;
    if (who.id !== window.DB.person().id) window.DB.setPerson(who.id);
  }

  function render() {
    currentRoute = parseHash();
    // Slice 3 gate: if nobody is signed in, the login screen owns the
    // route regardless of what the hash says. No real auth, no token —
    // a pretend sign-in only. Real builds need FSIS-0805 first.
    if (!window.DB.isSignedIn() && currentRoute.name !== 'login') {
      currentRoute = { name: 'login' };
    }
    lookAs(currentRoute);
    var html = '';
    switch (currentRoute.name) {
      case 'login':    html = window.SCREENS.loginScreen(); break;
      case 'building': html = window.SCREENS.buildingScreen(); break;
      case 'position': html = window.SCREENS.positionScreen(); break;
      case 'home':     html = window.SCREENS.home(currentRoute.position); break;
      case 'person':   html = window.OWNER.person(currentRoute.id); break;
      case 'folder':   html = window.SCREENS.folder(currentRoute.position, currentRoute.folder); break;
      case 'record':   html = window.SCREENS.record(currentRoute.id, currentRoute.position, currentRoute.folder); break;
      case 'report':   html = window.SCREENS.report(currentRoute.position); break;
      case 'floors':   html = window.SCREENS.floors(currentRoute.position); break;
      case 'punchlist':html = window.SCREENS.punchlist(currentRoute.id, currentRoute.position, currentRoute.folder); break;
      default: html = window.SCREENS.buildingScreen();
    }
    var viewing = currentRoute.name !== 'login' && window.DB.viewer();
    root.innerHTML = (viewing ? '<div class="view-bar"><span>Viewing as ' + escHtml(window.DB.person().name) + '</span><button data-owner="exit">Exit</button></div>' : '') + html;
    document.body.classList.toggle('viewing', !!viewing);
    document.body.classList.toggle('dark', ['building','position','home'].indexOf(currentRoute.name) >= 0 || !!document.querySelector('.band--dark'));
    // Fill every <img data-photo> the new HTML brought in. A photo lives
    // in IndexedDB now, so the src is resolved after render.
    if (window.PHOTOS) window.PHOTOS.resolveAll(root);
  }

  // The "Not saved" banner. One element in index.html, shown whenever the
  // last write to IndexedDB failed, hidden when the next write succeeds.
  function updateSaveBanner(ev) {
    var el = document.getElementById('save-failed');
    if (!el) return;
    if (ev && !ev.ok) { el.hidden = false; }
    else if (ev && ev.ok) { el.hidden = true; }
  }

  // ---- toast -----------------------------------------------------------
  function showToast(text) {
    toast.textContent = text;
    toast.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function () { toast.classList.remove('show'); }, 2200);
  }

  // ---- clicks ----------------------------------------------------------
  root.addEventListener('click', function (e) {
    var tgt = e.target.closest('[data-go],[data-move],[data-step],[data-switch-person],[data-gate],[data-canwait],[data-add],[data-signin],[data-signout],[data-add-plant],[data-plant],[data-pl-start],[data-pl-verdict],[data-pl-complete],[data-pl-add]');
    if (!tgt) return;

    if (tgt.hasAttribute('data-pl-start')) {
      e.preventDefault();
      // New punchlist on this room, inspector = current sample person.
      var roomId = tgt.dataset.plStart;
      var pos = tgt.dataset.pos || '';
      var fld = tgt.dataset.folder || '';
      var inspectorId = (window.DB.person() || {}).id || null;
      var pl = window.DB.create({
        type: 'punchlist',
        roomId: roomId,
        inspector: inspectorId,
        state: 'In progress',
        results: {},
        custom: []
      });
      go({ name: 'punchlist', id: pl.id, position: pos, folder: fld });
      return;
    }

    if (tgt.hasAttribute('data-pl-verdict')) {
      e.preventDefault();
      var pid = tgt.dataset.plVerdict;
      var itemKey = tgt.dataset.item;
      var verdict = tgt.dataset.value;
      var pl = window.DB.byId(pid);
      if (!pl || pl.state === 'Complete') return;
      var results = Object.assign({}, pl.results || {});
      var prev = results[itemKey] || {};
      // Same button tapped again clears the verdict.
      if (prev.verdict === verdict) {
        delete results[itemKey];
        window.DB.move(pid, { results: results }, { move: 'Clear', by: (window.DB.person() || {}).id, state: 'In progress', item: itemKey });
        return;
      }
      // Fail → create a snag the first time (reuse existing one on re-click).
      var snagId = prev.snagId;
      if (verdict === 'Fail' && !snagId) {
        var item = lookupPunchlistItem(pl, itemKey);
        var snag = window.DB.create({
          type: 'snag',
          place: pl.roomId,
          system: (item && item.system) || 'sys-unknown',
          problem: (item && item.label) || 'Punchlist fail',
          critical: false,
          state: 'New',
          person: null,
          due: 5,
          reporter: (window.DB.person() || {}).id,
          source: 'punchlist',
          punchlistId: pid
        });
        snagId = snag.id;
        showToast('Snag created');
      }
      results[itemKey] = Object.assign({}, prev, { verdict: verdict });
      if (snagId) results[itemKey].snagId = snagId;
      window.DB.move(pid, { results: results }, { move: verdict, by: (window.DB.person() || {}).id, state: 'In progress', item: itemKey });
      return;
    }

    if (tgt.hasAttribute('data-pl-add')) {
      e.preventDefault();
      var pid2 = tgt.dataset.plAdd;
      var pl2 = window.DB.byId(pid2);
      if (!pl2 || pl2.state === 'Complete') return;
      var input = document.querySelector('[data-pl-add-input="' + pid2 + '"]');
      var val = input ? input.value.trim() : '';
      if (!val) { showToast('Give the checkpoint a name'); return; }
      var custom = (pl2.custom || []).slice();
      var newKey = 'custom-' + (custom.length + 1);
      custom.push({ key: newKey, label: val, system: 'sys-unknown' });
      window.DB.move(pid2, { custom: custom }, { move: 'Add checkpoint', by: (window.DB.person() || {}).id, state: 'In progress', item: newKey });
      return;
    }

    if (tgt.hasAttribute('data-pl-complete')) {
      e.preventDefault();
      var pid3 = tgt.dataset.plComplete;
      var pl3 = window.DB.byId(pid3);
      if (!pl3 || pl3.state === 'Complete') return;
      window.DB.move(pid3, { state: 'Complete', completedAt: new Date().toISOString() }, { move: 'Complete', by: (window.DB.person() || {}).id, state: 'Complete' });
      showToast('Punchlist complete');
      var pos3 = tgt.dataset.pos || '';
      var fld3 = tgt.dataset.folder || '';
      go({ name: 'record', id: pl3.roomId, position: pos3, folder: fld3 });
      return;
    }

    if (tgt.hasAttribute('data-add-plant')) {
      e.preventDefault();
      // Minimal "+": prompt for a name, add a plant-item record. Francis
      // asked for this so he can add more roof-deck equipment later.
      var where = tgt.dataset.addPlant || 'roof-deck';
      var name = window.prompt('Name of plant item (' + where + ')');
      if (!name || !name.trim()) return;
      name = name.trim();
      var short = name.length > 10 ? name.slice(0, 10) : name;
      window.DB.create({
        type: 'plant-item',
        name: name,
        short: short,
        location: where,
        state: 'Installed'
      });
      showToast('Added "' + name + '"');
      return;
    }

    if (tgt.hasAttribute('data-plant')) {
      e.preventDefault();
      var pid = tgt.dataset.plant;
      var item = window.DB.byId(pid);
      if (item) showToast(item.name + ' — ' + (item.state || 'Installed'));
      return;
    }

    if (tgt.hasAttribute('data-signin')) {
      e.preventDefault();
      var who = window.PEOPLE.find(function (p) { return p.id === tgt.dataset.signin; });
      if (!who) { showToast('No such sample'); return; }
      window.DB.signIn(who.id);
      showToast('Signed in as ' + who.name);
      go({ name: 'home', position: who.position });
      return;
    }

    if (tgt.hasAttribute('data-signout')) {
      e.preventDefault();
      window.DB.signOut();
      showToast('Signed out');
      go({ name: 'login' });
      return;
    }

    if (tgt.dataset.canwait) {
      e.preventDefault();
      toggleCanWait(tgt.dataset.canwait);
      return;
    }

    if (tgt.dataset.add) {
      e.preventDefault();
      runAdd(tgt.dataset.add);
      return;
    }

    if (tgt.dataset.go) {
      e.preventDefault();
      var name = tgt.dataset.go;
      if (name === 'position' && tgt.dataset.sample) window.DB.setPerson(tgt.dataset.sample);
      if (name === 'home' && tgt.dataset.sample) window.DB.setPerson(tgt.dataset.sample);
      go({
        name: name,
        position: tgt.dataset.pos || currentRoute.position,
        folder:   tgt.dataset.folder,
        id:       tgt.dataset.id
      });
      return;
    }

    if (tgt.dataset.move && tgt.dataset.id) {
      e.preventDefault();
      runMove(tgt.dataset.move, tgt.dataset.id);
      return;
    }

    if (tgt.dataset.step) {
      e.preventDefault();
      window.DB.setStep(tgt.dataset.step);
      return;
    }

    if (tgt.hasAttribute('data-switch-person')) {
      e.preventDefault();
      switchSamplePerson();
      return;
    }

    if (tgt.dataset.gate) {
      // The App Owner has no work folders, so the gate just says how it stands.
      if (window.ACCESS.runsApp(window.DB.person())) {
        var says = tgt.getAttribute('aria-label');
        showToast(says[0].toUpperCase() + says.slice(1));
        return;
      }
      // Build a quick folder navigation from a tapped gate
      var gid = tgt.dataset.gate;
      var pos = currentRoute.position || 'chief-engineer';
      var map = { permits: 'permits', team: 'people', handover: 'files', fire: 'tests', power: 'tests', water: 'tests', cooling: 'tests', lifts: 'tests' };
      var folder = map[gid] || 'problems';
      // Chief has no tests folder; redirect to problems.
      if (pos === 'chief-engineer' && folder === 'tests') folder = 'problems';
      go({ name: 'folder', position: pos, folder: folder });
    }
  });

  // Hotel card click (no data-go on the card itself)
  root.addEventListener('click', function (e) {
    var card = e.target.closest('.hotel-card[data-go]');
    if (card) { go({ name: card.dataset.go }); }
  });

  // Form submit (report)
  root.addEventListener('submit', function (e) {
    if (e.target && e.target.id === 'reportForm') {
      e.preventDefault();
      submitReport(e.target);
    }
  });

  function switchSamplePerson() {
    // If multiple sample people on this position, cycle them.
    var cur = window.DB.person();
    if (!cur) return;
    var sameRole = window.PEOPLE.filter(function (p) { return p.position === cur.position && !p.closed; });
    if (sameRole.length <= 1) return;
    var idx = sameRole.findIndex(function (p) { return p.id === cur.id; });
    var nextPerson = sameRole[(idx + 1) % sameRole.length];
    window.DB.setPerson(nextPerson.id);
    showToast('Signed in as ' + nextPerson.name);
  }

  function runMove(button, id) {
    const r = window.DB.byId(id);
    const p = window.DB.person();
    if (!r || !p) return;
    if (!window.ACCESS.can(p, r, button)) { showToast('Not allowed'); return; }

    var entry = (window.MOVES_BY_TYPE[r.type] || []).find(function (m) { return m.button === button; });
    if (!entry) { showToast('Not allowed'); return; }

    // Table-level guards (not in history): e.g. room moves refuse while an open critical snag exists.
    if (entry.guard === 'noCriticalSnag') {
      var hasCrit = window.DB.of('snag').some(function (s) { return s.place === r.id && s.critical && s.state !== 'Closed'; });
      if (hasCrit) { showToast('Open critical snag — not allowed'); return; }
    }
    // Purchase: Area Manager approves up to the building's limit. Over that → Chief only.
    if (entry.guard === 'withinLimitOrChief') {
      var limit = (window.PROPERTY && window.PROPERTY.purchaseLimit) || 0;
      var total = (r.cost || 0) * (r.quantity || 1);
      if (total > limit && p.position === 'area-manager') { showToast('Over limit — Chief only'); return; }
    }

    collectNeeds(entry.needs || [], r, function (values) {
      if (!values) return;                                       // user cancelled
      // Retest creates a sibling record; all other moves update the existing one.
      if (entry.to === '__new' && r.type === 'test') {
        var nt = Object.assign({}, r, {
          id: null,
          state: 'Planned',
          due: typeof values.due === 'number' ? values.due : (r.due || 0),
          history: []
        });
        delete nt.photoAfter; delete nt.reading;
        var created = window.DB.create(nt);
        window.DB.move(created.id, { parentTest: r.id }, { move: 'Retest', by: p.id, state: 'Planned', reason: 'retest of ' + r.id });
        showToast('Retest scheduled');
        return;
      }
      // Normal path: patch the record + add one history line.
      var patch = Object.assign({ state: entry.to }, values);
      if (button === 'Assign' && values.person) patch.person = values.person;
      if (button === 'Reassign' && values.person) patch.person = values.person;
      if (button === 'Ready' && r.type === 'test' && values.tester) patch.person = values.tester;
      var histLine = Object.assign({ move: button, by: p.id, state: entry.to }, needsForHistory(values));
      window.DB.move(id, patch, histLine);
      showToast(button);
    });
  }

  // Keep history values human: drop blobs like photoAfter, keep text.
  function needsForHistory(values) {
    var out = {};
    Object.keys(values || {}).forEach(function (k) {
      if (k === 'photoAfter' || k === 'copy') return;            // blobs
      out[k] = values[k];
    });
    return out;
  }

  // Slide-up panel to collect every "needs" field one at a time.
  // Kinds: photo | days | text | one-of | tech-of-dept.
  function collectNeeds(needs, record, cb) {
    if (!needs || !needs.length) return cb({});
    var out = {};
    var i = 0;
    function next() {
      if (i >= needs.length) return cb(out);
      var n = needs[i++];
      askOne(n, record, function (val) {
        if (val === null) return cb(null);
        out[n.field] = val;
        next();
      });
    }
    next();
  }

  function askOne(n, record, done) {
    // Cancelling the camera returns null; collectNeeds then cancels the
    // whole move. Build 5 saved the fallback "stub.png" here, which the
    // user never actually took — stage 1 removes it.
    if (n.kind === 'photo') { window.PHOTOS.capture(function (v) { done(v); }); return; }
    if (n.kind === 'tech-of-dept') {
      var dept = window.ACCESS.deptOf(record);
      var techs = window.PEOPLE.filter(function (x) { return x.position === 'technician' && x.dept === dept && !x.closed; });
      if (!techs.length) { showToast('No technician in this dept'); return done(null); }
      openPanel(n.label, techs.map(function (t) { return { value: t.id, label: t.name }; }), done);
      return;
    }
    if (n.kind === 'system') {
      var opts = Object.keys(window.SYSTEMS).map(function (k) { return { value: k, label: window.SYSTEMS[k].name }; });
      openPanel(n.label, opts, done);
      return;
    }
    if (n.kind === 'one-of') {
      openPanel(n.label, (n.options || []).map(function (o) { return { value: o, label: o }; }), done);
      return;
    }
    if (n.kind === 'days') {
      openInput(n.label, 'number', function (v) {
        if (v === null) return done(null);
        var d = parseInt(v, 10);
        if (isNaN(d)) { showToast('A number, please'); return done(null); }
        done(d);
      });
      return;
    }
    // text (default)
    openInput(n.label, 'text', done);
  }

  function openPanel(label, options, done) {
    var panel = document.createElement('div');
    panel.className = 'needs-panel';
    panel.innerHTML = '<div class="needs-card">' +
      '<h3>' + escHtml(label) + '</h3>' +
      options.map(function (o) { return '<button class="needs-opt" data-v="' + escAttr(o.value) + '">' + escHtml(o.label) + '</button>'; }).join('') +
      '<button class="needs-cancel">Cancel</button>' +
      '</div>';
    document.body.appendChild(panel);
    panel.addEventListener('click', function (e) {
      if (e.target.classList.contains('needs-opt')) {
        var v = e.target.getAttribute('data-v');
        document.body.removeChild(panel);
        done(v);
      }
      if (e.target.classList.contains('needs-cancel')) {
        document.body.removeChild(panel);
        done(null);
      }
    });
  }

  function openInput(label, kind, done) {
    var panel = document.createElement('div');
    panel.className = 'needs-panel';
    panel.innerHTML = '<div class="needs-card">' +
      '<h3>' + escHtml(label) + '</h3>' +
      '<input class="needs-input" type="' + (kind === 'number' ? 'number' : 'text') + '" />' +
      '<div class="needs-row">' +
        '<button class="needs-cancel">Cancel</button>' +
        '<button class="needs-ok">OK</button>' +
      '</div></div>';
    document.body.appendChild(panel);
    var input = panel.querySelector('.needs-input');
    input.focus();
    panel.addEventListener('click', function (e) {
      if (e.target.classList.contains('needs-ok')) {
        var v = input.value.trim();
        document.body.removeChild(panel);
        done(v === '' ? null : v);
      }
      if (e.target.classList.contains('needs-cancel')) {
        document.body.removeChild(panel);
        done(null);
      }
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); panel.querySelector('.needs-ok').click(); }
      if (e.key === 'Escape') { panel.querySelector('.needs-cancel').click(); }
    });
  }

  function escHtml(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' })[c]; }); }
  function escAttr(s) { return escHtml(s); }

  function runAdd(type) {
    var p = window.DB.person();
    if (!p) return;
    var entry = (window.MOVES_BY_TYPE[type] || []).find(function (m) {
      return (m.button === 'Add' || m.button === 'Ask' || m.button === 'Post') && m.from === null;
    });
    if (!entry) { showToast('Not addable'); return; }
    if (entry.who.indexOf(p.position) < 0 && entry.who.indexOf('*') < 0) { showToast('Not allowed'); return; }
    collectNeeds(entry.needs || [], { type: type }, function (values) {
      if (!values) return;
      var rec = Object.assign({ type: type, state: entry.to, by: p.id, due: typeof values.due === 'number' ? values.due : values.startDate || 0 }, values);
      // For purchases the Approve guard needs the cost as a number
      if (type === 'purchase') {
        rec.cost = parseFloat(values.cost) || 0;
        rec.quantity = parseFloat(values.quantity) || 1;
      }
      // A file belongs to its system's department, so it shows in that folder.
      if (type === 'file') rec.dept = (window.SYSTEMS[values.system] || {}).dept;
      // For permits the Add state is "To confirm" per 02 section 7, not in moves table — admins/area add permits to confirm
      // For memos, timestamp
      if (type === 'memo') rec.at = new Date().toISOString();
      // Named after the real button: "not by the requester" looks for it.
      rec.history = [{ at: new Date().toISOString(), move: entry.button, by: p.id, state: entry.to }];
      window.DB.create(rec);
      showToast(entry.button + 'ed');
    });
  }

  function toggleCanWait(id) {
    var r = window.DB.byId(id);
    var p = window.DB.person();
    if (!r || !p) return;
    if (!window.ACCESS.canDefer(p, r)) { showToast('Not allowed'); return; }
    window.DB.move(id, { canWait: !r.canWait }, { move: r.canWait ? "Can't wait" : 'Can wait', by: p.id, state: r.state });
    showToast(r.canWait ? "No longer waiting" : 'Marked can wait');
  }

  // Photo capture, shrink and storage live in src/photos.js. The report
  // form and the collectNeeds panel both reach for PHOTOS.capture (prompts
  // the camera) and PHOTOS.shrink (for a file already picked from the form
  // input). A stored photo is a blob in IndexedDB; the record only carries
  // its id, so saving one record no longer rewrites every other photo.

  function submitReport(form) {
    var place = form.querySelector('#rp-place').value;
    var system = form.querySelector('#rp-system').value;
    var problem = (form.querySelector('input[name="rp-problem"]:checked') || {}).value;
    var critical = form.querySelector('#rp-critical').checked;
    var photoInput = form.querySelector('#rp-photo');
    var errEl = form.querySelector('.form-error');
    if (!errEl) {
      errEl = document.createElement('p'); errEl.className = 'form-error';
      form.insertBefore(errEl, form.firstChild);
    }
    errEl.textContent = '';
    if (!place || !system || !problem) { errEl.textContent = 'Fill all fields'; return; }

    // Lock the Send button so a double tap does not create two reports.
    var send = form.querySelector('.submit');
    if (send) { send.disabled = true; send.textContent = 'Sending…'; }

    function unlock() { if (send) { send.disabled = false; send.textContent = 'Send'; } }

    function finish(photoId) {
      var p = window.DB.person();
      var sys = window.SYSTEMS[system] || {};
      var r = {
        type: 'snag',
        place: place, system: system, problem: problem, critical: !!critical,
        state: 'New', reporter: p ? p.id : null, due: 0,
        photo: photoId || null, gate: sys.gate || null
      };
      var rec = window.DB.create(r);
      // If the place is a room and already Released, it reopens.
      if (/^room-/.test(place)) {
        var room = window.DB.byId(place);
        if (room && room.state === 'Released' && critical) {
          window.DB.move(place, { state: 'Inspection Required' }, { move: 'Reopen', by: 'app', state: 'Inspection Required', reason: 'critical snag' });
        }
      }
      // Wait on the write before navigating; a failure keeps the form and
      // its text, and never says "Reported".
      (rec && rec.__save || Promise.resolve({ ok: true })).then(function (res) {
        if (!res.ok) {
          errEl.textContent = 'Not saved. Free some space, then try again.';
          unlock();
          return;
        }
        showToast('Reported');
        go({ name: 'home', position: (p && p.position) || 'technician' });
      });
    }

    var file = photoInput.files && photoInput.files[0];
    if (!file) { finish(null); return; }
    window.PHOTOS.shrink(file).then(function (blob) {
      var pid = window.PHOTOS.nextId();
      return window.STORE.put('photos', { id: pid, blob: blob, at: new Date().toISOString() })
        .then(function () { return pid; });
    }).then(finish, function (err) {
      console.warn('report photo save failed', err);
      window.DB.markSaveFailed(err);
      errEl.textContent = 'Not saved. Free some space, then try again.';
      unlock();
    });
  }

  // ---- auto-fill system when a machine is picked -----------------------
  root.addEventListener('change', function (e) {
    if (e.target && e.target.id === 'rp-place') {
      var opt = e.target.options[e.target.selectedIndex];
      var sys = opt ? opt.getAttribute('data-system') : null;
      if (sys) {
        var sel = document.getElementById('rp-system');
        if (sel) { sel.value = sys; sel.disabled = true; }
      } else {
        var sel2 = document.getElementById('rp-system');
        if (sel2) sel2.disabled = false;
      }
    }
  });

  // ---- punchlist fail-note save (debounced on blur) --------------------
  var skipRender = false;
  // Save the note when the inspector tabs/clicks out of the textarea, not
  // every keystroke — a re-render on every keystroke would blow focus.
  root.addEventListener('focusout', function (e) {
    var el = e.target;
    if (!el || !el.hasAttribute) return;
    if (!el.hasAttribute('data-pl-note')) return;
    var pid = el.getAttribute('data-pl-note');
    var itemKey = el.getAttribute('data-item');
    var pl = window.DB.byId(pid);
    if (!pl || pl.state === 'Complete') return;
    var results = Object.assign({}, pl.results || {});
    var cur = results[itemKey] || {};
    if ((cur.note || '') === el.value) return;
    results[itemKey] = Object.assign({}, cur, { note: el.value });
    // Leaving the note is often a tap on another button. Re-rendering here
    // would swap that button out before the tap lands, so save silently.
    skipRender = true;
    // Also push the note onto the generated snag so it carries the detail.
    if (cur.snagId) {
      var snag = window.DB.byId(cur.snagId);
      if (snag) window.DB.move(snag.id, { note: el.value }, { move: 'Note', by: (window.DB.person() || {}).id, state: snag.state });
    }
    window.DB.move(pid, { results: results }, { move: 'Note', by: (window.DB.person() || {}).id, state: 'In progress', item: itemKey });
    skipRender = false;
  });

  // Find the template or custom checkpoint a results key refers to.
  function lookupPunchlistItem(pl, key) {
    var found = null;
    window.PUNCHLIST_TEMPLATE.forEach(function (cat) {
      cat.items.forEach(function (it) { if (it.key === key) found = it; });
    });
    if (!found) (pl.custom || []).forEach(function (it) { if (it.key === key) found = it; });
    return found;
  }

  // ---- boot ------------------------------------------------------------
  window.addEventListener('hashchange', render);
  window.DB.onChange(function () { if (!skipRender) render(); });
  window.DB.onSave(updateSaveBanner);
  // Wait for IndexedDB to open and the old localStorage copy to run (if
  // any), then draw. Otherwise we would flash the login screen before the
  // real signed-in account loads.
  window.DB.ready.then(function () {
    if (!location.hash) location.hash = !window.DB.isSignedIn() ? '#!login' : window.ACCESS.runsApp(window.DB.account()) ? '#!home/app-owner' : '#!building';
    render();
  }, function (e) {
    console.error('DB.ready failed', e);
    if (!location.hash) location.hash = '#!login';
    render();
  });

  // For owner.js, comments.js and smoke tests
  window.APP = { go: go, render: render, showToast: showToast, openPanel: openPanel, openInput: openInput };
})();
