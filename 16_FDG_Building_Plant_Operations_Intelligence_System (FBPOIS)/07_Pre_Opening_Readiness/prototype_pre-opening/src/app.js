// Router, boot, event wiring. Hash-based. The screen re-renders on every
// state change (DB.onChange) and route change (hashchange).

(function () {
  const root = document.getElementById('app');
  const toast = document.getElementById('toast');

  let currentRoute = { name: 'building' };
  let booted = false;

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
    if (parts[0] === 'place')    return { name: 'place', id: parts[1], position: parts[2], folder: parts[3] };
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
    else if (route.name === 'place') h += 'place/' + route.id + '/' + (route.position || '') + '/' + (route.folder || '');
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

  // Scroll a #floor-N section into view AFTER render() rebuilds the
  // DOM. The previous timing used setTimeout(60) and then a double
  // requestAnimationFrame — both are heuristics: the first could fire
  // before render finished, the second gets throttled when the tab is
  // backgrounded. Stage 7 holds the pending floor in a latch and
  // flushes it at the very end of render(), which is deterministic.
  // Behavior is "auto" (snap, no smooth animation) so rapid tap-
  // switches never queue overlapping scrolls that read as lag.
  var pendingScrollFloor = null;
  function scrollToFloor(fn) { pendingScrollFloor = fn; }
  function flushPendingScroll() {
    if (pendingScrollFloor === null) return;
    var fn = pendingScrollFloor;
    pendingScrollFloor = null;
    var el = document.getElementById('floor-' + fn);
    if (el) el.scrollIntoView({ behavior: 'auto', block: 'start' });
  }

  function render() {
    if (!booted) return;
    window.DB.refreshDates();
    var prevRoute = currentRoute && currentRoute.name;
    currentRoute = parseHash();
    // Leaving the floors screen clears the focused floor so the next
    // visit from the home picks a fresh default (the top released
    // floor), not a stale sticky choice.
    if (prevRoute === 'floors' && currentRoute.name !== 'floors' &&
        window.SCREENS && typeof window.SCREENS.setFocusFloor === 'function') {
      window.SCREENS.setFocusFloor(null);
    }
    // Stage 2: when users are hidden, u-owner is always signed in and
    // the login / position screens never show. The pre-opening home at
    // #!home/app-owner owns every route the hash does not specify.
    if (!window.SHOW_USERS) {
      if (!window.DB.isSignedIn()) window.DB.signIn('u-owner');
      if (currentRoute.name === 'login' || currentRoute.name === 'position' ||
          currentRoute.name === 'building') {
        currentRoute = { name: 'home', position: 'app-owner' };
      }
    } else if (!window.DB.isSignedIn() && currentRoute.name !== 'login') {
      // Build 5 gate kept alive for SHOW_USERS=true (U08).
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
      case 'place':    html = window.SCREENS.place(currentRoute.id, currentRoute.position, currentRoute.folder); break;
      case 'punchlist':html = window.SCREENS.punchlist(currentRoute.id, currentRoute.position, currentRoute.folder); break;
      default: html = window.SCREENS.buildingScreen();
    }
    var viewing = currentRoute.name !== 'login' && window.DB.viewer();
    root.innerHTML = (viewing ? '<div class="view-bar"><span>Viewing as ' + escHtml(window.DB.person().name) + '</span><button data-owner="exit">Exit</button></div>' : '') + html;
    document.body.classList.toggle('viewing', !!viewing);
    document.body.classList.toggle('inspecting', currentRoute.name === 'punchlist');
    document.body.classList.toggle('real', window.DB.isReal());
    showPhotos();
    document.body.classList.toggle('dark', ['building','position','home'].indexOf(currentRoute.name) >= 0 || !!document.querySelector('.band--dark'));
    // Fulfill any pending scroll request now that the DOM is in place.
    // Doing it inside render() instead of a timed callback means a
    // rapid sequence of focus taps never races the paint.
    flushPendingScroll();
  }

  // Stored photos are files, not text in the page: fetch each one shown.
  let shown = [];
  function showPhotos() {
    shown.forEach(function (u) { URL.revokeObjectURL(u); });
    shown = [];
    root.querySelectorAll('img[data-photo]').forEach(function (img) {
      window.DB.photo(img.dataset.photo).then(function (file) {
        if (!file) { img.alt = 'Photo missing'; return; }
        if (!img.isConnected) return;
        var url = URL.createObjectURL(file);
        shown.push(url); img.src = url;
      }).catch(function () { img.alt = 'Photo could not be read'; });
    });
  }

  // Says so only once the phone has really stored the change. A failed save
  // is announced by DB.onFail, below.
  function told(text) { return window.DB.flush().then(function (ok) { if (ok) showToast(text); return ok; }); }

  // ---- toast -----------------------------------------------------------
  function showToast(text) {
    toast.textContent = text;
    toast.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function () { toast.classList.remove('show'); }, 2200);
  }

  // ---- clicks ----------------------------------------------------------
  root.addEventListener('click', function (e) {
    var tgt = e.target.closest('[data-go],[data-move],[data-step],[data-switch-person],[data-gate],[data-canwait],[data-add],[data-signin],[data-signout],[data-add-plant],[data-plant],[data-pl-start],[data-pl-verdict],[data-pl-complete],[data-pl-add],[data-pl-group],[data-pl-photo],[data-pl-critical],[data-floor],[data-share],[data-solo-view],[data-room],[data-floor-goto],[data-floor-focus],[data-floor-view-toggle]');
    if (!tgt) return;

    if (tgt.dataset.soloView) { window.SCREENS.setSoloView(tgt.dataset.soloView); return; }
    if (tgt.dataset.room) {
      go({ name: 'place', id: tgt.dataset.room, position: tgt.dataset.pos || 'app-owner', folder: tgt.dataset.folder || 'rooms' });
      return;
    }
    if (tgt.dataset.floorGoto) {
      // Home → floors tap. Set focus first so the right section expands
      // after the route change (stage 6, 2026-12-27).
      var fn = tgt.dataset.floorGoto;
      window.SCREENS.setFocusFloor(fn);
      go({ name: 'floors', position: 'app-owner' });
      scrollToFloor(fn);
      return;
    }
    if (tgt.dataset.floorFocus) {
      // On the floors screen: switch the expanded floor without a route
      // change. Tap-to-switch only; nothing collapses the whole list on
      // purpose — showing "nothing" is not a useful state. The scroll
      // latch is set before render so render's flush catches it.
      var ff = tgt.dataset.floorFocus;
      window.SCREENS.setFocusFloor(ff);
      scrollToFloor(ff);
      render();
      return;
    }
    if (tgt.hasAttribute && tgt.hasAttribute('data-floor-view-toggle')) {
      // Stage 7: flip between focus-first (one floor) and show-all
      // (every floor). The same chip switches both directions.
      window.SCREENS.toggleShowAllFloors();
      render();
      return;
    }
    if (tgt.dataset.floor) { window.SCREENS.setFloor(tgt.dataset.floor); render(); return; }
    if (tgt.dataset.plGroup) { window.SCREENS.setGroup(tgt.dataset.pl, tgt.dataset.plGroup); render(); window.scrollTo(0, 0); return; }
    if (tgt.dataset.share) { share(window.SCREENS.snagsCsv()); return; }

    if (tgt.hasAttribute('data-pl-start')) {
      e.preventDefault();
      startPunchlist(tgt.dataset.plStart, tgt.dataset.pos || '', tgt.dataset.folder || '');
      return;
    }

    if (tgt.dataset.plPhoto) {
      e.preventDefault();
      var forSnag = tgt.dataset.plPhoto;
      promptPhoto(function (photoId) {
        var sn = window.DB.byId(forSnag);
        window.DB.move(forSnag, { photo: photoId }, { move: 'Photo', by: me(), state: sn.state });
        told('Photo saved');
      });
      return;
    }

    if (tgt.dataset.plCritical) {
      e.preventDefault();
      var cs = window.DB.byId(tgt.dataset.plCritical);
      window.DB.move(cs.id, { critical: !cs.critical }, { move: cs.critical ? 'Not critical' : 'Critical', by: me(), state: cs.state });
      return;
    }

    if (tgt.hasAttribute('data-pl-verdict')) {
      e.preventDefault();
      giveVerdict(tgt.dataset.plVerdict, tgt.dataset.item, tgt.dataset.value);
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
      told('Punchlist complete');
      var pos3 = tgt.dataset.pos || '';
      var fld3 = tgt.dataset.folder || '';
      go({ name: 'place', id: pl3.roomId, position: pos3, folder: fld3 });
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
      told('Added "' + name + '"');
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
      // Build a quick folder navigation from a tapped gate
      var gid = tgt.dataset.gate;
      var pos = currentRoute.position || (window.DB.person() || {}).position || 'chief-engineer';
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

  function me() { return (window.DB.person() || {}).id || null; }

  // ---- punchlist -------------------------------------------------------
  function startPunchlist(placeId, pos, fld) {
    var place = window.SCREENS.placeOf(placeId);
    if (!window.ACCESS.seesPlace(window.DB.person(), place)) { showToast('Not allowed'); return; }
    var begin = function (set) {
      if (!set) return;
      // Plant added on the drawing is asked for its type once.
      if (!place.set && place.record) window.DB.move(placeId, { set: set }, { move: 'Type', by: me(), state: place.record.state });
      var pl = window.DB.create({ type: 'punchlist', roomId: placeId, set: set, inspector: me(), state: 'In progress', results: {}, custom: [],
        history: [{ at: new Date().toISOString(), move: 'Start', by: me(), state: 'In progress' }] });
      go({ name: 'punchlist', id: pl.id, position: pos, folder: fld });
    };
    if (place.set) begin(place.set);
    else openPanel('What is it?', ['pump', 'heatpump', 'electrical', 'firepump', 'lift'].map(function (k) { return { value: k, label: window.PUNCHLISTS[k].label }; }), begin);
  }

  function giveVerdict(pid, itemKey, verdict) {
    var pl = window.DB.byId(pid);
    if (!pl || pl.state === 'Complete') return;
    var prev = (pl.results || {})[itemKey] || {};
    var snag = prev.snagId && window.DB.byId(prev.snagId);
    var next = prev.verdict === verdict ? null : verdict;            // the same button again clears the answer
    var put = function () {
      var results = Object.assign({}, pl.results || {}), now = Object.assign({}, prev);
      if (next) now.verdict = next; else delete now.verdict;
      if (next === 'Fail' && (!snag || snag.state === 'Closed')) now.snagId = failSnag(pl, itemKey).id;
      results[itemKey] = now;
      window.DB.move(pid, { results: results }, { move: next || 'Clear', by: me(), state: 'In progress', item: itemKey });
      if (next === 'Fail' && now.snagId !== prev.snagId) told('Snag created');
    };
    // A failed check left a snag behind. Never leave it open unnoticed.
    if (prev.verdict === 'Fail' && snag && snag.state !== 'Closed') {
      openPanel('This check has an open snag', [{ value: 'close', label: 'Close it, marked by mistake' }, { value: 'keep', label: 'Keep the snag open' }], function (what) {
        if (!what) return;
        if (what === 'close') window.DB.move(snag.id, { state: 'Closed' }, { move: 'Not a snag', by: me(), state: 'Closed', reason: 'check marked by mistake' });
        put();
      });
      return;
    }
    put();
  }
  function failSnag(pl, itemKey) {
    var item = lookupPunchlistItem(pl, itemKey) || {};
    var place = window.SCREENS.placeOf(pl.roomId) || {};
    var critical = !!item.safety, room = place.record;
    var snag = window.DB.create({
      type: 'snag', place: pl.roomId, problem: item.label || 'Punchlist fail',
      system: (item.system === 'own' ? place.system : item.system) || 'sys-unknown',
      critical: critical, state: 'New', person: null, due: 5, reporter: me(),
      source: 'punchlist', punchlistId: pl.id, ref: item.ref || null
    });
    reopenIfReleased(room, critical);
    return snag;
  }
  // A critical snag takes the release of its room or area back.
  function reopenIfReleased(place, critical) {
    if (critical && place && (place.type === 'room' || place.type === 'area') && place.state === 'Released') {
      window.DB.move(place.id, { state: 'Inspection Required' }, { move: 'Reopen', by: 'app', state: 'Inspection Required', reason: 'critical snag' });
    }
  }

  function share(text) {
    if (window.FBPOISNative) { window.FBPOISNative.share(text); return; }
    if (navigator.share) { navigator.share({ text: text }).catch(function () {}); return; }
    navigator.clipboard.writeText(text).then(function () { showToast('Copied'); });
  }

  function runMove(button, id) {
    const r = window.DB.byId(id);
    const p = window.DB.person();
    if (!r || !p) return;
    var entry = window.ACCESS.moveFor(p, r, button);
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
        delete nt.photoAfter; delete nt.reading; delete nt.dueOn; delete nt.sample;
        var created = window.DB.create(nt);
        window.DB.move(created.id, { parentTest: r.id }, { move: 'Retest', by: p.id, state: 'Planned', reason: 'retest of ' + r.id });
        told('Retest scheduled');
        return;
      }
      // Normal path: patch the record + add one history line.
      var patch = Object.assign({ state: entry.to }, values);
      if (button === 'Assign' && values.person) patch.person = values.person;
      if (button === 'Reassign' && values.person) patch.person = values.person;
      if (button === 'Ready' && r.type === 'test' && values.tester) patch.person = values.tester;
      var histLine = Object.assign({ move: button, by: p.id, state: entry.to }, needsForHistory(values));
      // Two moves that need two people, both made by the owner working alone.
      if (window.ACCESS.sameHand(p, r, entry)) histLine.same = true;
      window.DB.move(id, patch, histLine);
      told(button);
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
    if (n.kind === 'photo') { openPanel(n.label, [{ value: 'yes', label: 'Take or pick a photo' }], function (v) { if (v) promptPhoto(done); else done(null); }); return; }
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
    if (!window.ACCESS.runsApp(p) && entry.who.indexOf(p.position) < 0 && entry.who.indexOf('*') < 0) { showToast('Not allowed'); return; }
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
      told({ Add: 'Added', Ask: 'Asked', Post: 'Posted' }[entry.button]);
    });
  }

  function toggleCanWait(id) {
    var r = window.DB.byId(id);
    var p = window.DB.person();
    if (!r || !p) return;
    if (!window.ACCESS.canDefer(p, r)) { showToast('Not allowed'); return; }
    window.DB.move(id, { canWait: !r.canWait }, { move: r.canWait ? "Can't wait" : 'Can wait', by: p.id, state: r.state });
    told(r.canWait ? 'Marked can wait' : 'No longer waiting');
  }

  // Hands over the id of a photo that is stored with the next save. When the
  // camera is cancelled nothing happens, so no step passes without a photo.
  function promptPhoto(cb) {
    var inp = document.createElement('input');
    inp.type = 'file';
    inp.accept = 'image/*';
    inp.capture = 'environment';
    inp.onchange = function () {
      var file = inp.files && inp.files[0];
      if (file) shrink(file, function (small) { if (small) cb(window.DB.addPhoto(small)); });
    };
    inp.click();
  }

  // 1,280 px on the long side, as a file.
  function shrink(file, cb) {
    var url = URL.createObjectURL(file), img = new Image();
    var end = function (out) { URL.revokeObjectURL(url); if (!out) showToast('That photo could not be read'); cb(out); };
    img.onload = function () {
      var scale = Math.min(1, 1280 / Math.max(img.width, img.height));
      var c = document.createElement('canvas');
      c.width = Math.max(1, Math.round(img.width * scale)); c.height = Math.max(1, Math.round(img.height * scale));
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      c.toBlob(end, 'image/jpeg', 0.8);
    };
    img.onerror = function () { end(null); };
    img.src = url;
  }

  function submitReport(form) {
    var place = form.querySelector('#rp-place').value;
    var system = form.querySelector('#rp-system').value;
    var problem = (form.querySelector('input[name="rp-problem"]:checked') || {}).value;
    var critical = form.querySelector('#rp-critical').checked;
    var photoInput = form.querySelector('#rp-photo');
    if (!place || !system || !problem) { showToast('Fill all fields'); return; }

    var finish = function (photoId) {
      var p = window.DB.person();
      var sys = window.SYSTEMS[system] || {};
      var r = {
        type: 'snag',
        place: place,
        system: system,
        problem: problem,
        critical: !!critical,
        state: 'New',
        reporter: p ? p.id : null,
        due: 0,
        photo: photoId || null,
        gate: sys.gate || null
      };
      // The form stays as it is until the phone has stored the snag.
      skipRender = true;
      window.DB.create(r);
      reopenIfReleased(window.DB.byId(place), critical);
      told('Reported').then(function (ok) {
        skipRender = false;
        if (ok) go({ name: 'home', position: (p && p.position) || 'technician' });
      });
    };

    var file = photoInput.files && photoInput.files[0];
    if (file) shrink(file, function (small) { if (small) finish(window.DB.addPhoto(small)); });
    else finish(null);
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
    if (el.hasAttribute('data-pl-value')) {
      var vpl = window.DB.byId(el.dataset.pl), vres = Object.assign({}, vpl.results), was = vres[el.dataset.item] || {};
      if ((was.value || '') === el.value.trim()) return;
      vres[el.dataset.item] = Object.assign({}, was, { value: el.value.trim() });
      quietly(function () { window.DB.move(vpl.id, { results: vres }, { move: 'Reading', by: me(), state: vpl.state, item: el.dataset.item }); });
      return;
    }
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
    quietly(function () {
    // Also push the note onto the generated snag so it carries the detail.
    if (cur.snagId) {
      var snag = window.DB.byId(cur.snagId);
      if (snag) window.DB.move(snag.id, { note: el.value }, { move: 'Note', by: (window.DB.person() || {}).id, state: snag.state });
    }
    window.DB.move(pid, { results: results }, { move: 'Note', by: (window.DB.person() || {}).id, state: 'In progress', item: itemKey });
    });
  });
  // Save without drawing again, also when the save fails, so typed text stays.
  function quietly(change) {
    skipRender = true;
    change();
    window.DB.flush().then(function () { skipRender = false; });
  }

  // Find the template or custom checkpoint a results key refers to.
  function lookupPunchlistItem(pl, key) {
    var found = null;
    window.SCREENS.checksOf(pl).forEach(function (g) {
      g.items.forEach(function (it) { if (it.key === key) found = it; });
    });
    return found;
  }

  // ---- boot ------------------------------------------------------------
  window.addEventListener('hashchange', render);
  window.DB.onChange(function () { if (!skipRender) render(); });
  window.DB.onFail(function () { showToast('Not saved. Free some space, then try again'); });
  // A new day changes what is late, also when the app was never closed.
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden && /^(home|building|folder)$/.test(currentRoute.name)) render();
  });
  window.DB.ready().then(function () {
    booted = true;
    if (!window.SHOW_USERS) {
      if (!window.DB.isSignedIn()) window.DB.signIn('u-owner');
      if (!location.hash) location.hash = '#!home/app-owner';
    } else if (!location.hash) {
      location.hash = !window.DB.isSignedIn() ? '#!login' : window.ACCESS.runsApp(window.DB.account()) ? '#!home/app-owner' : '#!building';
    }
    render();
  }).catch(function (e) {
    console.error(e);
    root.innerHTML = '<div class="screen"><header class="band"><h1>Records did not open</h1></header><p class="start-error">Nothing was deleted. Free some space on this phone, then close and open the app.</p></div>';
  });

  // For owner.js, comments.js and smoke tests
  window.APP = { go: go, render: render, showToast: showToast, told: told, openPanel: openPanel, openInput: openInput };
})();
