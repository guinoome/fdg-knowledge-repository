// The App Owner's own screens: the hotel's settings, who can sign in, and the
// review comments. Everything is sample data on this phone. A real build needs
// FSIS-0804 and FSIS-0805 first.

window.OWNER = (function () {
  const ui = window.SCREENS.ui;
  const esc = ui.esc;
  // These two positions come with a team. A technician's team is asked for.
  const TEAM = { 'maintenance-supervisor': 'maintenance', 'plant-supervisor': 'operations' };

  function count(n, word) { return n + ' ' + word + (n === 1 ? '' : 's'); }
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
    window.DB.of('snag').forEach(function (s) {
      if (s.reporter === me.id && s.state !== 'Closed') rows.push(ui.nextRow({ record: s, label: ui.itemLabel(s), sub: s.state }));
    });
    return '' +
      '  <div class="big-stat" data-comments><b>' + ui.dayCount(step) + '</b><span>' + esc(window.PROPERTY.name) + ' · ' + esc(step.label) + '</span></div>' +
      ui.folderTabs('owner', [
        { id: 'hotel',     label: 'Hotel' },
        { id: 'accounts',  label: 'People' },
        { id: 'positions', label: 'View as', go: 'position' },
        { id: 'comments',  label: 'Comments', n: comments, state: comments ? 'lime' : '' },
        { id: 'changes',   label: 'Changes' },
        { id: 'app',       label: 'App' }
      ]) +
      ui.renderNext(rows.slice(0, 3).join(''), 'owner');
  }

  function folder(id) {
    return { hotel: hotel, accounts: accounts, comments: comments, changes: changes, app: app }[id]();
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
      '  <button type="button" class="action-btn action-btn--soft" data-owner="restore">Restore sample</button>' +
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
      '<p class="owner-note">Comments and changes stay on this phone. Only Send shares your comments.</p>' +
      '</div>');
  }

  // ---- actions ------------------------------------------------------------
  function told(saved, text) { window.APP.showToast(saved ? text : 'Phone storage is full. Not saved'); }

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
      window.DB.restore(what === 'all');
      window.APP.showToast('Sample restored');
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
    if (act === 'restore') restore();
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

  return { home: home, folder: folder, person: person };
})();
