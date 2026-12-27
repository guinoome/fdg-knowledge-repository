// The owner's own screens: all the work of the hotel on one home, and the
// hotel's settings, who can sign in, and the review comments. Everything stays
// on this phone. Before other people or other hotels use it, a build needs
// FSIS-0804 and FSIS-0805.

window.OWNER = (function () {
  const ui = window.SCREENS.ui;
  const esc = ui.esc;
  // These two positions come with a team. A technician's team is asked for.
  const TEAM = { 'maintenance-supervisor': 'maintenance', 'plant-supervisor': 'operations' };

  function count(n, word) { return n + ' ' + word + (n === 1 ? '' : 's'); }
  const PAGES = ['hotel', 'accounts', 'comments', 'changes', 'app', 'more'];
  function has(id) { return PAGES.indexOf(id) >= 0; }
  function openTasks(id) {
    return window.DB.all().filter(function (r) {
      return (r.type === 'snag' || r.type === 'test') && r.person === id && !window.GATES_LOGIC.done(r);
    }).length;
  }
  function role(p) {
    return window.SCREENS.positionLabel(p.position) + (p.dept ? ' · ' + p.dept : '');
  }
  function when(at) {
    return new Date(at).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  }

  // ---- screens ------------------------------------------------------------
  function home() {
    var step = window.DB.step();
    var me = window.DB.person();
    var comments = window.COMMENTS.list().length;
    var open = window.DB.of('snag').filter(function (s) { return s.state !== 'Closed'; });
    var problems = window.GATES_LOGIC.allBlockers().length;
    var count_ = function (type, test) { return window.DB.of(type).filter(test).length; };
    var tests = count_('test', function (r) { return r.state === 'Failed' || (r.state !== 'Accepted' && r.due < 0); });
    var rows = [];
    var add = function (label, sub, go) { rows.push(ui.nextRow({ label: label, sub: sub, go: go })); };
    window.PROPERTY.steps.forEach(function (s) {
      if (s.daysFromToday < 0) add(s.label, 'Last day passed', 'data-go="folder" data-folder="hotel"');
    });
    // Work left with someone who can no longer do it.
    window.PEOPLE.forEach(function (p) {
      if ((p.closed || p.position !== 'technician') && openTasks(p.id)) {
        add(p.name, count(openTasks(p.id), 'open task'), 'data-go="person" data-id="' + esc(p.id) + '"');
      }
    });
    if (comments) add(count(comments, 'comment'), 'Ready to send', 'data-go="folder" data-folder="comments"');
    open.filter(function (s) { return s.state === 'Completed' || s.state === 'Verified'; }).forEach(function (s) {
      rows.push(ui.nextRow({ record: s, label: ui.itemLabel(s), sub: 'Fixed', button: 'Verify' }));
    });
    window.DB.of('punchlist').filter(function (p) { return p.state === 'In progress'; }).forEach(function (p) {
      add((window.SCREENS.placeOf(p.roomId) || {}).name || 'Punchlist', ui.punchlistLine(p.roomId), 'data-go="punchlist" data-id="' + esc(p.id) + '" data-pos="app-owner" data-folder="rooms"');
    });
    return '' +
      '  <div class="big-row chief-steps" data-comments>' + ui.stepCards(step) + '</div>' +
      ui.folderTabs('owner', [
        { id: 'rooms',    label: 'Rooms',    n: count_('room', function (r) { return r.state === 'Ready for Inspection'; }) },
        { id: 'snags',    label: 'Snags',    n: open.length, state: open.some(function (s) { return s.critical; }) ? 'blocker' : open.length ? 'late' : '' },
        { id: 'plant',    label: 'Plant' },
        { id: 'tests',    label: 'Tests',    n: tests, state: tests ? 'late' : '' },
        { id: 'problems', label: 'Problems', n: problems, state: problems ? 'blocker' : '' },
        { id: 'summary',  label: 'Summary' },
        { id: 'permits',    label: 'Permits' },
        { id: 'files',      label: 'Files' },
        { id: 'purchasing', label: 'Buying' }
      ]) +
      (rows.length ? ui.renderNext(rows.slice(0, 3).join(''), 'owner') : '') +
      '  <div class="pic">' + window.BUILDING.fullBuilding({ step: step }) + '</div>' +
      '  <button class="floors-link" data-go="floors" data-pos="app-owner">All floors →</button>' +
      ui.folderTabs('owner', [
        { id: 'hotel',     label: 'Hotel' },
        { id: 'accounts',  label: 'People' },
        { id: 'positions', label: 'View as', go: 'position' },
        { id: 'comments',  label: 'Comments', n: comments, state: comments ? 'lime' : '' },
        { id: 'changes',   label: 'Changes' },
        { id: 'app',       label: 'App' }
      ]);
  }

  function folder(id) {
    return { hotel: hotel, accounts: accounts, comments: comments, changes: changes, app: app, more: more }[id]();
  }

  // The nine-cell solo home carries most work; the rest live under "More".
  function more() {
    var open = window.DB.of('snag').filter(function (s) { return s.state !== 'Closed'; }).length;
    var tests = window.DB.of('test').filter(function (r) {
      return r.state === 'Failed' || (r.state !== 'Accepted' && r.due < 0);
    }).length;
    var rooms = window.DB.of('room').filter(function (r) { return r.state === 'Ready for Inspection'; }).length;
    var problems = window.GATES_LOGIC.allBlockers().length;
    var links = [
      { f: 'rooms',      l: 'Rooms',      n: rooms },
      { f: 'snags',      l: 'Snags',      n: open },
      { f: 'tests',      l: 'Tests',      n: tests },
      { f: 'problems',   l: 'Problems',   n: problems },
      { f: 'summary',    l: 'Summary' },
      { f: 'purchasing', l: 'Buying' },
      { f: 'files',      l: 'Files' },
      { f: 'comments',   l: 'Comments',   n: window.COMMENTS.list().length },
      { f: 'changes',    l: 'Changes' },
      { f: 'hotel',      l: 'Hotel' },
      { f: 'app',        l: 'App' }
    ];
    return page('More', HOME,
      '<ul class="list">' + links.map(function (x) {
        var sub = x.n === undefined ? '' : count(x.n, 'item');
        return row(x.l, sub, 'data-go="folder" data-pos="app-owner" data-folder="' + esc(x.f) + '"');
      }).join('') + '</ul>');
  }
  function page(title, back, body) {
    return '<div class="screen owner-screen">' +
      '  <header class="band band--dark">' +
      '    <button class="back" ' + back + ' aria-label="Back">←</button>' +
      '    <h1>' + esc(title) + '</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' + body + '</div>';
  }
  const HOME = 'data-go="home" data-pos="app-owner"';

  function hotel() {
    var steps = window.PROPERTY.steps;
    return page('Hotel', HOME,
      '<form class="report-form" id="hotelForm" novalidate>' +
      '  <p class="owner-note">Saved on this phone only.</p>' +
      '  <label class="tap"><span>Name</span><input class="field" name="hotel" maxlength="40" autocomplete="off" value="' + esc(window.PROPERTY.name) + '"></label>' +
      '  <div class="tap" role="group" aria-labelledby="ht-floors"><span id="ht-floors">Floors that open first</span><div class="floor-picks">' +
      window.PROPERTY.floors.map(function (f) {
        return '<label class="chip"><input type="checkbox" name="floor" value="' + f + '"' + (steps[0].floors.indexOf(f) >= 0 ? ' checked' : '') + '> ' + f + '</label>';
      }).join('') + '</div></div>' +
      steps.map(function (s, i) {
        return '<label class="tap"><span>' + (i ? esc(s.label) : 'First floors') + ', last day</span><input class="field" type="date" name="' + s.id + '" value="' + window.DB.lastDay(s) + '"></label>';
      }).join('') +
      '  <p class="form-error" role="alert"></p>' +
      '  <button class="submit">Save</button>' +
      (window.DB.isReal() ? '  <p class="owner-note">These are your hotel’s own records. The sample was removed.</p>' :
        '  <button type="button" class="action-btn" data-owner="real">Start with my hotel</button>' +
        '  <button type="button" class="action-btn action-btn--soft" data-owner="restore">Restore sample</button>') +
      '</form>');
  }

  function accounts() {
    var order = window.SCREENS.POSITIONS.map(function (p) { return p.id; });
    var list = window.PEOPLE.slice().sort(function (a, b) {
      return (a.closed ? 1 : 0) - (b.closed ? 1 : 0) || order.indexOf(a.position) - order.indexOf(b.position);
    });
    return page('People', HOME,
      '<ul class="list">' + list.map(function (p) {
        return row(p.name, role(p) + (p.closed ? ' · Closed' : ''), 'data-go="person" data-id="' + esc(p.id) + '"');
      }).join('') + '</ul>' +
      '<button class="add-fab" data-owner="add">+ Add person</button>');
  }
  function row(label, sub, go) {
    return '<li class="list-row"><div class="row-text"><div class="row-label">' + esc(label) + '</div><div class="row-sub">' + esc(sub) + '</div></div>' +
      (go ? '<button class="row-arrow" ' + go + ' aria-label="Open ' + esc(label) + '">' + ui.iconSvg('arrow') + '</button>' : '') + '</li>';
  }

  function person(id) {
    var p = window.DB.personById(id);
    var me = window.DB.person();
    if (!p || !window.ACCESS.runsApp(me)) return window.SCREENS.noAccess();
    var button = function (act, label, soft) {
      return '<button class="action-btn' + (soft ? ' action-btn--soft' : '') + '" data-owner="' + act + '" data-id="' + esc(p.id) + '">' + label + '</button>';
    };
    var fact = function (label, value) { return '<div><dt>' + label + '</dt><dd>' + esc(value) + '</dd></div>'; };
    var lines = window.DB.log().filter(function (l) { return l.about === p.id; }).reverse();
    return page(p.name, 'data-go="folder" data-pos="app-owner" data-folder="accounts"',
      '<div class="record-body">' +
      '<dl class="facts">' +
        fact('Position', role(p)) + fact('Account', p.closed ? 'Closed' : 'Open') + fact('Open tasks', openTasks(p.id)) +
      '</dl>' +
      (window.ACCESS.manages(me, p)
        ? '<div class="record-actions">' + (p.closed ? button('reopen', 'Reopen account')
            : button('view', 'View as ' + esc(p.name)) + button('position', 'Change position', true) + button('close', 'Close account', true)) + '</div>'
        : '<p class="owner-note">This is your own account. Nobody changes their own position.</p>') +
      (lines.length ? '<h2 class="owner-head">Changes</h2><ul class="record-history">' + lines.map(function (l) {
        return '<li>' + esc(l.text) + ' · ' + when(l.at) + '</li>';
      }).join('') + '</ul>' : '') +
      '</div>');
  }

  function comments() {
    var list = window.COMMENTS.list();
    return page('Comments', HOME,
      '<ul class="list" data-comments>' + (list.map(function (c, i) {
        return row(c.text, c.screen + ' · ' + when(c.at), 'data-owner="open" data-i="' + i + '"');
      }).join('') || '<li class="empty">No comments yet</li>') + '</ul>' +
      (list.length ? '<div class="owner-foot"><button class="submit" data-owner="send">Send all</button></div>' : ''));
  }

  function changes() {
    return page('Changes', HOME,
      '<ul class="list">' + (window.DB.log().reverse().map(function (l) {
        return row(l.text, ((window.DB.personById(l.by) || {}).name || l.by) + ' · ' + when(l.at));
      }).join('') || '<li class="empty">No changes yet</li>') + '</ul>');
  }

  function app() {
    var r = window.COMMENTS.release();
    return page('App', HOME,
      '<div class="record-body" data-release>' +
      (r ? '<dl class="facts"><div><dt>Version</dt><dd>' + esc(r.version) + '</dd></div><div><dt>Build</dt><dd>' + esc(r.build) + '</dd></div><div><dt>New</dt><dd>' + esc(r.notes) + '</dd></div></dl>' : '') +
      (window.FBPOISNative ? '<div class="record-actions"><button class="action-btn" data-owner="check">Check for update</button></div>' : '') +
      '<p class="owner-note">Records, photos and comments stay on this phone. There is no backup yet: if the phone is lost, they are lost. Share your snag list often.</p>' +
      '</div>');
  }

  // ---- actions ------------------------------------------------------------
  // A failed save is announced by the store itself.
  function told(saved, text) { saved.then(function (ok) { if (ok) window.APP.showToast(text); }); }

  function askPosition(done) {
    var options = window.SCREENS.POSITIONS.filter(function (x) { return x.id !== 'app-owner'; });
    window.APP.openPanel('Position', options.map(function (x) { return { value: x.id, label: x.label }; }), function (position) {
      if (!position) return;
      if (position !== 'technician') { done(position, TEAM[position] || null); return; }
      window.APP.openPanel('Team', [{ value: 'maintenance', label: 'Maintenance' }, { value: 'operations', label: 'Operations' }], function (dept) {
        if (dept) done(position, dept);
      });
    });
  }
  function addPerson() {
    window.APP.openInput('Sample name', 'text', function (name) {
      if (!name) return;
      if (name.length > 30) { window.APP.showToast('Use a shorter name'); return; }
      if (window.PEOPLE.some(function (p) { return p.name.toLowerCase() === name.toLowerCase(); })) { window.APP.showToast('That name is taken'); return; }
      askPosition(function (position, dept) {
        told(window.DB.setAccount(null, { name: name, position: position, dept: dept },
          name + ' added as ' + window.SCREENS.positionLabel(position)), name + ' can sign in');
      });
    });
  }
  // Purchases over the limit, decisions and late work all end at the Chief.
  function lastChief(p) {
    return p.position === 'chief-engineer' && !window.PEOPLE.some(function (x) {
      return x.position === 'chief-engineer' && !x.closed && x.id !== p.id;
    });
  }
  function changePosition(p) {
    askPosition(function (position, dept) {
      if (position === p.position && dept === p.dept) { window.APP.showToast('Nothing changed'); return; }
      if (lastChief(p) && position !== p.position) { window.APP.showToast('Add another Chief Engineer first'); return; }
      told(window.DB.setAccount(p.id, { position: position, dept: dept },
        p.name + ': ' + role(p) + ' to ' + role({ position: position, dept: dept })), 'Position changed');
    });
  }
  function closeAccount(p) {
    if (lastChief(p)) { window.APP.showToast('Add another Chief Engineer first'); return; }
    var n = openTasks(p.id);
    window.APP.openPanel('Close ' + p.name + '’s account?' + (n ? ' ' + count(n, 'open task') + ' will need someone else.' : ''),
      [{ value: 'yes', label: 'Close account' }], function (yes) {
        if (yes) told(window.DB.setAccount(p.id, { closed: true }, p.name + ': account closed'), 'Account closed');
      });
  }
  function restore() {
    window.APP.openPanel('Restore sample. Your comments stay.', [
      { value: 'records', label: 'Records only' },
      { value: 'all', label: 'Records, hotel and people' }
    ], function (what) {
      if (!what) return;
      told(window.DB.restore(what === 'all'), 'Sample restored');
    });
  }
  function startReal() {
    if (!window.DB.hasOwnDays()) { window.APP.showToast('Set both last days and tap Save first'); return; }
    window.APP.openPanel('Start with ' + window.PROPERTY.name + '? Sample snags, people posts, purchases and files are removed for good. Your comments stay.',
      [{ value: 'yes', label: 'Start with my hotel' }], function (yes) {
        if (!yes) return;
        told(window.DB.startReal(), 'Ready for your hotel');
        window.APP.go({ name: 'home', position: 'app-owner' });
      });
  }

  function saveHotel(form) {
    var steps = window.PROPERTY.steps;
    var name = form.elements.hotel.value.trim();
    var floors = Array.from(form.querySelectorAll('[name="floor"]:checked')).map(function (x) { return Number(x.value); });
    var days = steps.map(function (s) { return form.elements[s.id].value; });
    var error = !name ? 'Give the hotel a name' :
      !floors.length ? 'Pick at least one floor' :
      days.some(function (d) { return !d; }) ? 'Pick both last days' :
      days[1] < days[0] ? 'The soft opening comes after the first floors' : '';
    form.querySelector('.form-error').textContent = error;
    if (error) return;

    var change = {}, lines = [];
    if (name !== window.PROPERTY.name) { change.name = name; lines.push('Hotel name changed'); }
    if (floors.join() !== steps[0].floors.join()) { change.floors = floors; lines.push('First floors: ' + floors.join(', ')); }
    steps.forEach(function (s, i) {
      if (days[i] === window.DB.lastDay(s)) return;
      // Both days are kept once one is typed, so they count down together.
      change.days = {}; steps.forEach(function (x, j) { change.days[x.id] = days[j]; });
      lines.push((i ? s.label : 'First floors') + ', last day: ' +
        new Date(days[i]).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }));
    });
    if (!lines.length) { window.APP.showToast('Nothing changed'); return; }
    told(window.DB.setSetup(change, lines), 'Saved');
  }

  const root = document.getElementById('app');
  root.addEventListener('click', function (e) {
    var b = e.target.closest('[data-owner]');
    if (!b) return;
    var act = b.dataset.owner;
    if (act === 'exit') { window.APP.go({ name: 'home', position: 'app-owner' }); return; }
    var me = window.DB.person();
    if (!window.ACCESS.runsApp(me)) return;
    if (act === 'restore' && !window.DB.isReal()) restore();
    if (act === 'real' && !window.DB.isReal()) startReal();
    if (act === 'add') addPerson();
    if (act === 'send') window.COMMENTS.send();
    if (act === 'check') window.FBPOISNative.checkForUpdate();
    if (act === 'open') location.hash = window.COMMENTS.list()[Number(b.dataset.i)].hash;
    var p = window.DB.personById(b.dataset.id);
    if (!window.ACCESS.manages(me, p)) return;
    if (act === 'view') { window.APP.go({ name: 'home', position: p.position }); window.DB.setPerson(p.id); }
    if (act === 'position') changePosition(p);
    if (act === 'close') closeAccount(p);
    if (act === 'reopen') told(window.DB.setAccount(p.id, { closed: false }, p.name + ': account reopened'), 'Account reopened');
  });
  root.addEventListener('submit', function (e) {
    if (e.target.id !== 'hotelForm') return;
    e.preventDefault();
    if (window.ACCESS.runsApp(window.DB.person())) saveHotel(e.target);
  });

  return { home: home, folder: folder, person: person, has: has };
})();
