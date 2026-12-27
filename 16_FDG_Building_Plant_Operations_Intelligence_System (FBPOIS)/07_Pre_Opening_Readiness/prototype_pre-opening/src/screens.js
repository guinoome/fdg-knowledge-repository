// All screens. Entry: Building → Position. Then per-position Home + folders +
// record cards + report form. Route is via window.location.hash.

window.SCREENS = (function () {
  const $ = function (sel, root) { return (root || document).querySelector(sel); };
  const esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]; }); };

  // ---- helpers ------------------------------------------------------------
  function placeLabel(place) {
    if (/^room-/.test(place)) {
      var m = /^room-(\d+)/.exec(place);
      if (m) {
        var n = parseInt(m[1], 10);
        return 'Room ' + n;
      }
    }
    var area = window.PROPERTY.publicAreas.find(function (a) { return a.id === place; });
    if (area) return area.name;
    var machine = window.PROPERTY.machines.find(function (m) { return m.id === place; });
    if (machine) return machine.name;
    var added = window.DB.byId(place);
    return added && added.name || place;
  }
  // Anything a punchlist can be made for: a room, a public area or a machine.
  // `set` names its checks in PUNCHLISTS; unknown plant is asked for once.
  function placeOf(id) {
    var r = window.DB.byId(id);
    var m = window.PROPERTY.machines.find(function (x) { return x.id === id; });
    if (r && (r.type === 'room' || r.type === 'area')) return { id: id, name: placeLabel(id), set: r.type, record: r };
    if (!m && !(r && r.type === 'plant-item')) return null;
    var sys = (m || r).system || null;
    return { id: id, name: (m || r).name, system: sys, record: r || null, set: r && r.set || (/heatpump/.test(id) ? 'heatpump' :
      { 'sys-fire': 'firepump', 'sys-lift': 'lift', 'sys-power': 'electrical', 'sys-water': 'pump', 'sys-chiller': 'pump' }[sys] || null) };
  }
  // Every machine once: the fixed list, then what was added on the drawing.
  function plantList() {
    var fixed = window.PROPERTY.machines.map(function (m) { return m.id; });
    return fixed.concat(window.DB.of('plant-item').map(function (p) { return p.id; }).filter(function (id) { return fixed.indexOf(id) < 0; })).map(placeOf);
  }
  // The checks of one punchlist. One finished before the trades were added
  // keeps only the checks it had.
  function checksOf(pl) {
    var groups = (window.PUNCHLISTS[pl.set || 'room'] || window.PUNCHLISTS.room).groups;
    if (pl.state === 'Complete' && !pl.set) {
      groups = groups.map(function (g) { return { group: g.group, items: g.items.filter(function (it) { return (pl.results || {})[it.key]; }) }; })
        .filter(function (g) { return g.items.length; });
    }
    return (pl.custom || []).length ? groups.concat([{ group: 'Added', items: pl.custom }]) : groups;
  }
  // A stored photo is filled in after the screen is drawn (app.js).
  function photoHtml(id, caption) {
    if (!id) return '';
    return '<figure class="record-photo"><img ' + (/^data:/.test(id) ? 'src' : 'data-photo') + '="' + esc(id) + '" alt="' + esc(caption) + '"/><figcaption>' + esc(caption) + '</figcaption></figure>';
  }
  function sysShort(sysId) { var s = window.SYSTEMS[sysId]; return s ? (s.short || s.name) : sysId; }

  function snagTitle(s) {
    var place = placeLabel(s.place);
    var short = sysShort(s.system);
    // 02 section 2 title rules:
    //   Room → "Room 906 AC", Area → "Lobby door", Machine → "STP blower".
    if (/^room-/.test(s.place) || /^area-/.test(s.place)) return place + ' ' + short;
    return placeLabel(s.place);
  }
  function snagSubline(s) {
    if (s.state === 'Completed' || s.state === 'Verified') return 'Fixed';
    var d = window.DB.daysFromToday(s.due);
    if (d < 0) return (-d) + ' days late';
    return s.problem;
  }
  function dueText(delta) {
    var d = window.DB.daysFromToday(delta);
    if (d === 0) return 'Due today';
    if (d < 0)   return (-d) + ' days late';
    if (d === 1) return 'Due tomorrow';
    return 'Due in ' + d + ' days';
  }
  function badge(state) {
    // Done, On time, Late, Blocker, No data
    var cls = 'badge ' + (state || 'nodata').toLowerCase().replace(/\s+/g, '-');
    return '<span class="' + cls + '">' + esc(state) + '</span>';
  }

  // ---- entry: Login (slice 3) --------------------------------------------
  // Sample sign-in only: pick one of 10 sample people. No password, no
  // token, no backend — the app remembers who you picked. A real build
  // must pass FSIS-0805 (JWT, session revocation, deletion, lockouts)
  // before release; this screen is NOT that.
  function loginScreen() {
    var byPosition = {};
    window.PEOPLE.filter(function (p) { return !p.closed; }).forEach(function (p) { (byPosition[p.position] = byPosition[p.position] || []).push(p); });
    var sections = POSITIONS.map(function (pos) {
      var list = byPosition[pos.id] || [];
      if (!list.length) return '';
      return '<div class="login-pos">' +
        '<div class="login-pos-label"><span class="login-pos-icon">' + iconSvg(pos.icon) + '</span>' + esc(pos.label) + '</div>' +
        '<ul class="login-people">' +
        list.map(function (p) {
          return '<li><button class="login-btn" data-signin="' + esc(p.id) + '">' +
            '<span class="login-name">' + esc(p.name) + '</span>' +
            '<span class="login-sub">' + esc(pos.label) + (p.dept ? ' · ' + esc(p.dept) : '') + '</span>' +
          '</button></li>';
        }).join('') +
        '</ul>' +
        '</div>';
    }).join('');
    return '' +
      '<div class="screen login-screen">' +
      '  <header class="band">' +
      '    <h1>Sign in</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <p class="login-note">Pick a sample person. No password — a real build needs FSIS-0805 first.</p>' +
      '  <div class="login-list">' + sections + '</div>' +
      '</div>';
  }

  // ---- entry: Building ----------------------------------------------------
  function buildingScreen() {
    var step = window.DB.step();
    var blockers = countBlockersFor(step);
    return '' +
      '<div class="screen building-screen">' +
      '  <header class="band"><h1>Pre-opening</h1></header>' +
      '  <ul class="hotel-list">' +
      '    <li class="hotel-card" tabindex="0" role="button" aria-label="Open ' + esc(window.PROPERTY.name) + '" data-go="position">' +
      '      <div class="hotel-art">' + window.BUILDING.fullBuilding({}) + '</div>' +
      '      <div class="hotel-meta">' +
      '        <strong>' + esc(window.PROPERTY.name) + '</strong>' +
      '        <span class="sample-tag">Sample</span>' +
      '        <div class="hotel-stats"><b>' + dayCount(step) + '</b> ' + stepName(step) + ' · ' + blockers + ' blockers</div>' +
      '      </div>' +
      '    </li>' +
      '    <li class="hotel-card dim" aria-label="Second hotel, no data">' +
      '      <div class="hotel-art hotel-art--empty"></div>' +
      '      <div class="hotel-meta">' +
      '        <strong>Second hotel</strong>' +
      '        <div class="hotel-stats">No data</div>' +
      '      </div>' +
      '    </li>' +
      '  </ul>' +
      '</div>';
  }

  // "20 days" "to 2 floors". A last day can also be today or already past.
  function dayCount(step) {
    var n = step.daysFromToday;
    return n === 0 ? 'Today' : Math.abs(n) + (Math.abs(n) === 1 ? ' day' : ' days') + (n < 0 ? ' ago' : '');
  }
  function stepName(step) { return (step.daysFromToday > 0 ? 'to ' : '') + step.label.toLowerCase(); }

  // ---- entry: Position ----------------------------------------------------
  // The App Owner signs in but is not a hotel position to walk into.
  const POSITIONS = [
    { id: 'app-owner',              label: 'App Owner',               icon: 'key' },
    { id: 'chief-engineer',         label: 'Chief Engineer',          icon: 'star' },
    { id: 'area-manager',           label: 'Area Manager',            icon: 'map' },
    { id: 'duty-engineer',          label: 'Duty Engineer',           icon: 'shield' },
    { id: 'service-manager',        label: 'Engineering Service Manager', icon: 'shield' },
    { id: 'maintenance-supervisor', label: 'Maintenance Supervisor',  icon: 'wrench' },
    { id: 'plant-supervisor',       label: 'Plant Supervisor',        icon: 'gauge' },
    { id: 'technician',             label: 'Technician',              icon: 'tool' },
    { id: 'admin-assistant',        label: 'Admin Assistant',         icon: 'file' }
  ];
  // The first open account in a position, or nobody.
  function personIn(positionId) {
    return window.PEOPLE.find(function (p) { return p.position === positionId && !p.closed; });
  }
  function positionScreen() {
    var owner = window.ACCESS.runsApp(window.DB.account());
    return '' +
      '<div class="screen position-screen">' +
      '  <header class="band">' +
      '    <button class="back" ' + (owner ? 'data-go="home" data-pos="app-owner" aria-label="Back to home"' : 'data-go="building" aria-label="Back to hotel"') + '>←</button>' +
      '    <h1 data-screen="Positions">' + esc(window.PROPERTY.name) + '</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <div class="pic pic--neutral">' + window.BUILDING.fullBuilding({ neutral: true }) + '</div>' +
      '  <ul class="pos-list">' +
      POSITIONS.filter(function (p) { return p.id !== 'app-owner' && personIn(p.id); }).map(function (p) {
        return '<li><button class="pos-btn" data-go="home" data-pos="' + p.id + '" data-sample="' + esc(personIn(p.id).id) + '">' +
          '<span class="pos-icon">' + iconSvg(p.icon) + '</span>' +
          '<span class="pos-label">' + esc(p.label) + '</span>' +
        '</button></li>';
      }).join('') +
      '  </ul>' +
      '</div>';
  }

  function iconSvg(name) {
    const paths = {
      star:'<path d="M12 2l3 7h7l-5.5 4 2 7L12 16l-6.5 4 2-7L2 9h7z"/>',
      map:'<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/>',
      shield:'<path d="M12 2l9 4v6c0 5-4 9-9 10-5-1-9-5-9-10V6z"/>',
      wrench:'<path d="M14 3a5 5 0 014 8l6 6-3 3-6-6a5 5 0 01-8-4 5 5 0 013-5l2 3 2-2-3-2z"/>',
      gauge:'<circle cx="12" cy="12" r="10"/><path d="M12 12l5-3" stroke="currentColor" fill="none"/>',
      tool:'<path d="M3 21l6-6 3 3-6 6zM14 4l6 6-4 4-6-6z"/>',
      file:'<path d="M6 2h8l4 4v16H6z"/>',
      key:'<path fill-rule="evenodd" d="M8 6a6 6 0 105.7 8H16v3h3v-3h3v-4h-8.3A6 6 0 008 6zm0 4a2 2 0 110 4 2 2 0 010-4z"/>',
      arrow:'<path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2"/>'
    };
    return '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">' + (paths[name] || paths.file) + '</svg>';
  }

  // ---- Solo home (stage 2 + 3, SHOW_USERS=false) -------------------------
  // One screen the owner sees first. Target: target-screens-red.png.
  // Operations and Maintenance sit in the bottom bar but do not open yet
  // (U09); Pre-opening is the only tab that acts. The Progress/Punchlist
  // switch toggles the drawing in place without changing the hash.
  var soloView = 'progress';
  // Which floor is expanded on the floors screen; null picks a default.
  var focusFloor = null;
  // Stage 7: the floors screen can also open every floor at once. The
  // chip in its headline toggles this flag.
  var showAllFloors = false;
  function setSoloView(v) {
    soloView = (v === 'punchlist') ? 'punchlist' : 'progress';
    window.APP.render();
  }
  function soloHome() {
    var step = window.DB.step();
    var steps = window.PROPERTY.steps;
    var problems = window.GATES_LOGIC.allBlockers().length;
    var snags = window.DB.of('snag').filter(function (s) { return s.state !== 'Closed'; }).length;
    var tests = window.DB.of('test').filter(function (r) {
      return r.state === 'Failed' || (r.state !== 'Accepted' && r.due < 0);
    }).length;
    var toDo = problems + snags + tests;

    var dateTiles = steps.map(function (s) {
      var active = s.id === step.id;
      return '<button class="date-tile' + (active ? ' active' : '') + '" data-step="' + s.id + '">' +
        '<span class="d-days">' + dayCount(s) + '</span>' +
        '<span class="d-name">' + esc(s.label) + '</span>' +
        '</button>';
    }).join('');

    // Nine cells: Power/Water/Fire/Lifts/Cooling → plant, Permits/Team/
    // Handover → their own folders, More → a fallback hub.
    var cellDest = {
      power:    'plant', water:    'plant', fire:     'plant',
      lifts:    'plant', cooling:  'plant',
      permits:  'permits', team: 'accounts', handover: 'summary', more: 'more'
    };
    var cellsHtml = window.HOME_CELLS.map(function (c) {
      var dest = cellDest[c.key] || 'more';
      return '<button class="cell" data-go="folder" data-pos="app-owner" data-folder="' + dest + '">' +
        '<span class="cell-label">' + esc(c.label) + '</span>' +
        '</button>';
    }).join('');

    // Legend swatches: construction stages under Progress; punchlist
    // states under Punchlist. Safety is the stop sign in both legends.
    var legend;
    if (soloView === 'progress') {
      legend = '' +
        '<span><i class="sw" style="background:' + window.NOT_BUILT.color + '"></i>' + esc(window.NOT_BUILT.label) + '</span>' +
        window.STAGES.map(function (s) {
          return '<span><i class="sw" style="background:' + s.color + '"></i>' + esc(s.label) + '</span>';
        }).join('');
    } else {
      legend = window.PUNCH_STATES.map(function (s) {
        if (s.id === 'safety') return '<span><i class="stop" aria-hidden="true"></i>' + esc(s.label) + '</span>';
        return '<span><i class="sw" style="background:' + s.color + '"></i>' + esc(s.label) + '</span>';
      }).join('');
    }

    var pic = window.BUILDING.soloBuilding({ step: step, view: soloView });

    return '' +
      '<div class="screen home home-solo" data-position="app-owner" data-view="' + soloView + '">' +
      safetyBanner() +
      '  <header class="home-band">' +
      '    <span class="fdg-mark">FDG</span>' +
      '    <span class="hotel-name">' + esc(window.PROPERTY.name) + '</span>' +
      '    <span class="sample-tag">Sample</span>' +
      '    <button class="gear" data-go="folder" data-pos="app-owner" data-folder="app" aria-label="Settings">⚙</button>' +
      '  </header>' +
      '  <div class="date-tiles">' + dateTiles + '</div>' +
      '  <div class="view-switch" role="tablist">' +
      '    <button class="vs' + (soloView === 'progress' ? ' active' : '') + '" data-solo-view="progress" role="tab" aria-selected="' + (soloView === 'progress') + '">Progress</button>' +
      '    <button class="vs' + (soloView === 'punchlist' ? ' active' : '') + '" data-solo-view="punchlist" role="tab" aria-selected="' + (soloView === 'punchlist') + '">Punchlist</button>' +
      '  </div>' +
      '  <div class="headline">' +
      '    <span class="num">' + toDo + '</span>' +
      '    <span class="lbl">to do before ' + esc(step.label.toLowerCase()) + '</span>' +
      '  </div>' +
      '  <div class="pic">' + pic + '</div>' +
      '  <div class="legend">' + legend + '</div>' +
      '  <div class="cells">' + cellsHtml + '</div>' +
      '  <nav class="bottom-bar" role="tablist" aria-label="Sections">' +
      '    <span class="bb active" role="tab" aria-selected="true">Pre-opening</span>' +
      '    <span class="bb">Operations <span class="tag">Next</span></span>' +
      '    <span class="bb">Maintenance <span class="tag">Last</span></span>' +
      '  </nav>' +
      '</div>';
  }

  // ---- Home (per position) -----------------------------------------------
  function home(positionId) {
    // Solo mode: one owner, no sign-in, three sections at the bottom.
    if (!window.SHOW_USERS && positionId === 'app-owner') return soloHome();
    // Walking into a position opens its first sample person.
    var p = window.DB.person();
    if (!p || p.position !== positionId) {
      if (personIn(positionId)) window.DB.setPerson(personIn(positionId).id);
      p = window.DB.person();
      if (!p || p.position !== positionId) return noAccess();
    }
    const posDef = POSITIONS.find(function (x) { return x.id === positionId; });
    const title = posDef ? posDef.label : positionId;

    // Build pic + big + folders + next per position
    var content = '';
    if (positionId === 'app-owner')                  content = window.OWNER.home();
    else if (positionId === 'chief-engineer')        content = homeChief(p);
    else if (positionId === 'area-manager')          content = homeArea(p);
    else if (positionId === 'duty-engineer' || positionId === 'service-manager') content = homeDuty(p);
    else if (positionId === 'maintenance-supervisor')content = homeMaintSup(p);
    else if (positionId === 'plant-supervisor')      content = homePlantSup(p);
    else if (positionId === 'technician')            content = homeTech(p);
    else if (positionId === 'admin-assistant')       content = homeAdmin(p);
    else content = '<p>Unknown position.</p>';

    // Slice 6 — the "All floors" expand-view is offered to roles whose
    // home already shows the big building picture.
    var hasBuildingPic = ['chief-engineer','area-manager','duty-engineer','service-manager','maintenance-supervisor'].indexOf(positionId) >= 0;
    var floorsLink = hasBuildingPic ? '<button class="floors-link" data-go="floors" data-pos="' + positionId + '">All floors →</button>' : '';
    return '' +
      '<div class="screen home" data-position="' + positionId + '">' +
      safetyBanner() +
      '  <header class="band band--dark">' +
      (positionId === 'app-owner' ? '' : '    <button class="back" data-go="position" aria-label="Back to position">←</button>') +
      '    <h1 data-switch-person>' + esc(title) + '</h1>' +
      '    <span class="person" title="Sample person">' + esc((p && p.name) || '-') + '</span>' +
      '    <button class="signout" data-signout aria-label="Sign out">Sign out</button>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      content +
      floorsLink +
      '  <button class="report-fab" data-go="report" aria-label="Report a snag">' + iconSvg('tool') + ' Report</button>' +
      '</div>';
  }

  function safetyBanner() {
    var s = window.DB.safety();
    if (!s) return '';
    return '<div class="safety" role="alert">⚠ ' + esc(s) + '</div>';
  }

  function stepCards(cur) {
    return window.PROPERTY.steps.map(function (s) {
      var blockers = countBlockersFor(s);
      var selected = s.id === cur.id;
      return '<button class="big-step' + (selected ? ' selected' : '') + '" data-step="' + s.id + '" aria-pressed="' + selected + '">' +
        '<b>' + dayCount(s) + '</b><span>' + esc(s.label) + '</span>' +
        '<em>' + blockers + ' blockers</em></button>';
    }).join('');
  }

  // One word for how an item stands, by the same rules as the ten gates.
  function standing(r) {
    var has = function (b) { return b.item.id === r.id; };
    if (window.GATES_LOGIC.done(r)) return 'Done';
    if (window.GATES_LOGIC.allBlockers().some(has)) return 'Blocker';
    if (window.DB.daysFromToday(r.due) < 0 || window.GATES_LOGIC.allLate().some(has)) return 'Late';
    return 'On time';
  }
  function positionLabel(id) {
    return (POSITIONS.find(function (x) { return x.id === id; }) || {}).label || id;
  }

  // ---- Chief Engineer ----------------------------------------------------
  function homeChief(p) {
    const cur = window.DB.step();
    const stepsHtml = stepCards(cur);

    const problems = window.GATES_LOGIC.allBlockers(); // across both steps
    const decisions = window.DB.of('decision').filter(function (d) { return d.state === 'Waiting'; });
    const probCount = problems.length;
    const decCount  = decisions.length;

    // Next: blockers of the chosen step first, then others, oldest due first.
    const next = chiefNext(cur);

    return '' +
      '  <div class="big-row chief-steps">' + stepsHtml + '</div>' +
      '  <div class="pic">' + window.BUILDING.fullBuilding({ step: cur }) + '</div>' +
      folderTabs('chief', [
        { id: 'problems',  label: 'Problems',  n: probCount, state: probCount ? 'blocker' : '' },
        { id: 'decisions', label: 'Decisions', n: decCount,  state: decCount ? 'late' : '' },
        { id: 'summary',   label: 'Summary',   n: 0,          state: '' }
      ]) +
      renderNext(next, 'chief');
  }
  function countBlockersFor(step) {
    var n = 0;
    window.GATES.forEach(function (g) {
      var gs = window.GATES_LOGIC.gateState(g.id, step);
      if (gs.state === 'Blocker') n++;
    });
    return n;
  }
  function chiefNext(step) {
    var blockers = window.GATES_LOGIC.allBlockers();
    // Sort: chosen step's blockers first, then others, then by due
    blockers.sort(function (a, b) {
      var sa = a.step === step.id ? 0 : 1;
      var sb = b.step === step.id ? 0 : 1;
      if (sa !== sb) return sa - sb;
      return (a.item.due || 0) - (b.item.due || 0);
    });
    return blockers.slice(0, 3).map(function (b) {
      return nextRow({ record: b.item, label: itemLabel(b.item), sub: subtext(b.item), button: null });
    }).join('');
  }
  function itemLabel(r) {
    if (r.type === 'snag') return snagTitle(r);
    if (r.type === 'test') return r.name;
    if (r.type === 'room') return 'Room ' + r.number;
    if (r.type === 'area') return r.name;
    if (r.type === 'permit') return r.name;
    if (r.type === 'post') return r.name;
    if (r.type === 'purchase') return r.item;
    if (r.type === 'file') return r.name || r.kind;
    if (r.type === 'memo') return r.title || '(memo)';
    if (r.type === 'decision') return r.question || r.name || '(decision)';
    if (r.type === 'machine') return r.name;
    if (r.type === 'meter') return r.name;
    if (r.type === 'turnover') return r.name;
    return r.id;
  }
  function subtext(r) {
    if (r.type === 'test' && r.state === 'Failed') return 'Failed';
    var d = window.DB.daysFromToday(r.due);
    if (d < 0) return (-d) + ' days late';
    return r.state;
  }

  // ---- Area Manager -------------------------------------------------------
  function homeArea(p) {
    const area = window.PROPERTY.areas[0];
    const cur = window.DB.step();
    // 19/24 on 2-floors from his floors
    const myFloors = area.floors.filter(function (f) { return cur.floors === 'all' || cur.floors.indexOf(f) >= 0; });
    const roomsOnMine = window.DB.of('room').filter(function (r) { return myFloors.indexOf(r.floor) >= 0; });
    const released = roomsOnMine.filter(function (r) { return r.state === 'Released'; }).length;
    const big = released + '/' + roomsOnMine.length;

    const opsCount = areaCount(p, 'operations');
    const maintCount = areaCount(p, 'maintenance');
    const adminCount = areaAdminCount();
    const approvalsCount = areaApprovalsCount(p);

    return '' +
      '  <div class="big-stat"><b>' + big + '</b><span>rooms released · ' + esc(cur.label.toLowerCase()) + '</span></div>' +
      '  <div class="pic">' + window.BUILDING.fullBuilding({ step: cur, focusFloors: area.floors }) + '</div>' +
      folderTabs('area', [
        { id: 'operations',  label: 'Operations',  n: opsCount },
        { id: 'maintenance', label: 'Maintenance', n: maintCount, state: maintCount ? 'late' : '' },
        { id: 'admin',       label: 'Admin',       n: adminCount, state: adminCount ? 'late' : '' },
        { id: 'approvals',   label: 'Approvals',   n: approvalsCount, state: approvalsCount ? 'late' : '' },
        { id: 'team',        label: 'Team',        n: 0 }
      ]) +
      renderNext(areaNext(p), 'area');
  }
  function areaCount(p, dept) {
    return window.DB.all().filter(function (r) {
      if (r.type !== 'snag' && r.type !== 'test' && r.type !== 'room' && r.type !== 'area') return false;
      if (!window.ACCESS.sees(p, r)) return false;
      var rd = window.ACCESS.deptOf(r);
      if (rd !== dept) return false;
      if (window.GATES_LOGIC.done(r)) return false;
      if (r.canWait) return false;
      // Blockers or late
      var d = window.DB.daysFromToday(r.due);
      return r.critical || d < 0 || (r.type === 'test' && r.state === 'Failed');
    }).length;
  }
  function areaAdminCount() {
    // Blockers + late in admin folders he sees
    var n = 0;
    window.DB.of('permit').forEach(function (p) { if (p.state !== 'Checked' && p.state !== 'Not needed' && !p.canWait) { var d = window.DB.daysFromToday(p.due); if (p.critical || d < 0) n++; } });
    window.DB.of('post').forEach(function (p)   { if (p.state !== 'Trained' && !p.canWait) { var d = window.DB.daysFromToday(p.due); if (d < 0) n++; } });
    return n;
  }
  function areaApprovalsCount(p) {
    // Purchases Requested within limit + permits Issued needing Check + permits To confirm
    var limit = window.PROPERTY.purchaseLimit;
    var n = 0;
    window.DB.of('purchase').forEach(function (x) {
      if (x.state === 'Requested' && x.by !== p.id && (x.cost || 0) <= limit) n++;
    });
    window.DB.of('permit').forEach(function (x) {
      if (x.state === 'Issued') n++;
      if (x.state === 'To confirm') n++;
    });
    return n;
  }
  function areaNext(p) {
    var out = [];
    // 1. purchases to approve
    window.DB.of('purchase').forEach(function (x) {
      if (x.state === 'Requested' && x.by !== p.id && (x.cost || 0) <= window.PROPERTY.purchaseLimit) {
        out.push(nextRow({ record: x, label: x.item, sub: 'Requested', button: null, open: x.id }));
      }
    });
    // 2. permits to check
    window.DB.of('permit').forEach(function (x) {
      if (x.state === 'Issued') out.push(nextRow({ record: x, label: x.name, sub: 'Check', button: null, open: x.id }));
    });
    // 3. blockers/late in area
    window.DB.all().forEach(function (r) {
      if ((r.type === 'snag' || r.type === 'test') && !window.GATES_LOGIC.done(r) && !r.canWait) {
        var area = window.PROPERTY.areas[0];
        if (!window.ACCESS.sees(p, r)) return;
        var d = window.DB.daysFromToday(r.due);
        if (d < 0) out.push(nextRow({ record: r, label: itemLabel(r), sub: (-d) + ' days late', button: null, open: r.id }));
      }
    });
    return out.slice(0, 3).join('');
  }

  // ---- Duty Engineer / Service Manager -----------------------------------
  function homeDuty(p) {
    const cur = window.DB.step();
    const verify = countVerify();
    return '' +
      '  <div class="big-stat"><b>' + verify + '</b><span>to verify</span></div>' +
      '  <div class="pic">' + window.BUILDING.fullBuilding({ step: cur, marked: dutyMarkedRooms() }) + '</div>' +
      folderTabs('duty', [
        { id: 'operations',  label: 'Operations',  n: dutyFolderCount('operations') },
        { id: 'maintenance', label: 'Maintenance', n: dutyFolderCount('maintenance') },
        { id: 'admin',       label: 'Admin',       n: dutyFolderCount('admin') },
        { id: 'verify',      label: 'Verify',      n: verify, state: verify ? 'lime' : '' },
        { id: 'turnover',    label: 'Turnover',    n: 1 }
      ]) +
      renderNext(dutyNext(p), 'duty');
  }
  function dutyMarkedRooms() {
    var marked = {};
    window.DB.of('room').forEach(function (r) {
      if (r.state === 'Ready for Inspection') marked[r.id] = 'dot';
    });
    return marked;
  }
  function countVerify() {
    var n = 0;
    window.DB.of('snag').forEach(function (s) { if (s.state === 'Verified') n++; });
    window.DB.of('test').forEach(function (t) { if (t.state === 'Passed') n++; });
    window.DB.of('room').forEach(function (r) { if (r.state === 'Ready for Inspection') n++; });
    window.DB.of('area').forEach(function (a) { if (a.state === 'Ready for Inspection') n++; });
    return n;
  }
  function dutyFolderCount(dept) {
    // blockers + late items for this department. canWait items still count:
    // they're not finished, they just rolled into a later step (T21).
    var n = 0;
    window.DB.all().forEach(function (r) {
      if (dept === 'admin') {
        if (r.type !== 'permit' && r.type !== 'purchase' && r.type !== 'file' && r.type !== 'post') return;
      } else if (dept === 'operations') {
        if (r.type !== 'snag' && r.type !== 'test' && r.type !== 'file') return;
        var rd = window.ACCESS.deptOf(r);
        if (rd !== 'operations') return;
      } else if (dept === 'maintenance') {
        if (r.type !== 'snag' && r.type !== 'test' && r.type !== 'room' && r.type !== 'area' && r.type !== 'file') return;
        var rd2 = window.ACCESS.deptOf(r);
        if (rd2 !== 'maintenance') return;
      }
      if (window.GATES_LOGIC.done(r)) return;
      var d = window.DB.daysFromToday(r.due);
      if (r.state === 'Failed' || d < 0) n++;
    });
    return n;
  }
  function dutyNext(p) {
    var out = [];
    // 1. snags to close
    window.DB.of('snag').forEach(function (s) {
      if (s.state === 'Verified' && window.ACCESS.can(p, s, 'Close')) {
        out.push(nextRow({ record: s, label: snagTitle(s), sub: 'Close', button: 'Close', open: s.id }));
      }
    });
    // 2. tests to accept
    window.DB.of('test').forEach(function (t) {
      if (t.state === 'Passed') out.push(nextRow({ record: t, label: t.name, sub: 'Accept', button: null, open: t.id }));
    });
    // 3. rooms to release
    window.DB.of('room').forEach(function (r) {
      if (r.state === 'Ready for Inspection' && window.ACCESS.can(p, r, 'Release')) {
        out.push(nextRow({ record: r, label: 'Room ' + r.number, sub: 'Release', button: 'Release', open: r.id }));
      }
    });
    return out.slice(0, 3).join('');
  }

  // ---- Maintenance Supervisor --------------------------------------------
  function homeMaintSup(p) {
    const waiting = window.DB.of('snag').filter(function (s) {
      var rd = window.ACCESS.deptOf(s);
      return rd === 'maintenance' && (s.state === 'New' || s.state === 'Completed');
    }).length;

    const snagsCount = supSnagsCount('maintenance');
    const testsCount = supTestsCount('maintenance');
    const roomsCount = supRoomsCount();
    const filesCount = supFilesCount('maintenance');
    const teamCount = 0;

    const cur = window.DB.step();
    return '' +
      '  <div class="big-stat"><b>' + waiting + '</b><span>snags waiting</span></div>' +
      '  <div class="pic">' + window.BUILDING.fullBuilding({ step: cur, focusFloors: cur.floors === 'all' ? null : cur.floors, marked: maintSupMarkedRooms() }) + '</div>' +
      folderTabs('maint', [
        { id: 'snags', label: 'Snags', n: snagsCount, state: snagsCount ? 'late' : '' },
        { id: 'tests', label: 'Tests', n: testsCount, state: testsCount ? 'late' : '' },
        { id: 'rooms', label: 'Rooms', n: roomsCount },
        { id: 'team',  label: 'Team',  n: teamCount },
        { id: 'files', label: 'Files', n: filesCount }
      ]) +
      renderNext(maintSupNext(p), 'maint');
  }
  function supSnagsCount(dept) {
    // Per the Maintenance/Plant Supervisor spec: "New, Completed, late and
    // blockers". A blocker = critical + (failed OR past due). "critical but
    // not late" is not yet a blocker, so it's not added here.
    var count = 0;
    window.DB.of('snag').forEach(function (s) {
      var rd = window.ACCESS.deptOf(s);
      if (rd !== dept) return;
      if (s.state === 'Closed') return;
      if (s.state === 'New' || s.state === 'Completed') { count++; return; }
      var d = window.DB.daysFromToday(s.due);
      var late = d < 0;
      var blocker = s.critical && (late || s.state === 'Failed');
      if (late || blocker) count++;
    });
    return count;
  }
  function supTestsCount(dept) {
    // "blockers and late tests": a test becomes a blocker/late item when
    // it has failed or passed its due date. Being critical by itself is not
    // yet a blocker (02 section 5 state table). canWait items still show so
    // that nothing hides from the person who owns the next move (T21).
    var n = 0;
    window.DB.of('test').forEach(function (t) {
      var rd = window.ACCESS.deptOf(t);
      if (rd !== dept) return;
      if (t.state === 'Accepted') return;
      var d = window.DB.daysFromToday(t.due);
      if (t.state === 'Failed' || d < 0) n++;
    });
    return n;
  }
  function supRoomsCount() {
    // rooms + areas in Repair In Progress with NO open snag
    var n = 0;
    window.DB.of('room').forEach(function (r) {
      if (r.state !== 'Repair In Progress') return;
      var hasOpen = window.DB.of('snag').some(function (s) { return s.place === r.id && s.state !== 'Closed'; });
      if (!hasOpen) n++;
    });
    return n;
  }
  function supFilesCount(dept) {
    return window.DB.of('file').filter(function (f) { return f.dept === dept && f.state === 'Received'; }).length;
  }
  function maintSupMarkedRooms() {
    var marked = {};
    window.DB.of('snag').forEach(function (s) {
      if (/^room-/.test(s.place) && s.critical && s.state !== 'Closed') return; // red already set in building.js
      if (/^room-/.test(s.place) && (s.state === 'New' || s.state === 'Completed')) {
        if (window.ACCESS.deptOf(s) === 'maintenance') marked[s.place] = 'dot';
      }
    });
    return marked;
  }
  function maintSupNext(p) {
    // Per 4_Maintenance-Supervisor/PROMPT.md: one row from each bucket,
    // in order 1..5, three rows at most. Overflow to the next bucket if a
    // bucket is empty.
    var buckets = [];
    // 1. blockers/late tests the supervisor can move (Ready/Passed/Failed moves)
    buckets.push(window.DB.of('test')
      .filter(function (t) { return window.ACCESS.deptOf(t) === 'maintenance' && t.state !== 'Accepted'; })
      .filter(function (t) {
        var d = window.DB.daysFromToday(t.due);
        return t.state === 'Failed' || d < 0 || (t.critical && (d < 0 || t.state === 'Failed'));
      })
      .sort(function (a, b) {
        if ((a.critical ? 0 : 1) !== (b.critical ? 0 : 1)) return (a.critical ? 0 : 1) - (b.critical ? 0 : 1);
        return (a.due || 0) - (b.due || 0);
      })
      .map(function (t) { return nextRow({ record: t, label: t.name, sub: t.state, button: null, open: t.id }); })
    );
    // 2. New snags (Assign)
    buckets.push(window.DB.of('snag')
      .filter(function (s) { return s.state === 'New' && window.ACCESS.deptOf(s) === 'maintenance'; })
      .sort(sortByStepThenDue)
      .map(function (s) { return nextRow({ record: s, label: snagTitle(s), sub: 'Assign', button: 'Assign', open: s.id }); })
    );
    // 3. Completed snags (Check)
    buckets.push(window.DB.of('snag')
      .filter(function (s) { return s.state === 'Completed' && window.ACCESS.deptOf(s) === 'maintenance'; })
      .sort(sortByStepThenDue)
      .map(function (s) { return nextRow({ record: s, label: snagTitle(s), sub: 'Check', button: 'Check', open: s.id }); })
    );
    // 4. Rooms to hand over (Ready)
    buckets.push(window.DB.of('room')
      .filter(function (r) { return r.state === 'Repair In Progress' && !window.DB.of('snag').some(function (s) { return s.place === r.id && s.state !== 'Closed'; }); })
      .sort(function (a, b) { return (a.due || 0) - (b.due || 0); })
      .map(function (r) { return nextRow({ record: r, label: 'Room ' + r.number, sub: 'Ready', button: 'Ready', open: r.id }); })
    );
    // 5. Files to check (Received → Check)
    buckets.push(window.DB.of('file')
      .filter(function (f) { return f.dept === 'maintenance' && f.state === 'Received'; })
      .map(function (f) { return nextRow({ record: f, label: f.name, sub: 'Check', button: null, open: f.id }); })
    );
    return pickFromBuckets(buckets, 3);
  }

  // Pick up to `n` rows total: one from each bucket in order; if a bucket is
  // empty or short, move on and come back to take more from fuller buckets.
  function pickFromBuckets(buckets, n) {
    var picked = [];
    var indices = buckets.map(function () { return 0; });
    while (picked.length < n) {
      var tookThisPass = false;
      for (var i = 0; i < buckets.length && picked.length < n; i++) {
        if (indices[i] < buckets[i].length) {
          picked.push(buckets[i][indices[i]++]);
          tookThisPass = true;
        }
      }
      if (!tookThisPass) break;
    }
    return picked.join('');
  }
  function sortByStepThenDue(a, b) {
    // Items on a floor that opens first come before others
    function opens(x) {
      var m = /^room-(\d+)/.exec(x.place || '');
      return m && window.PROPERTY.steps[0].floors.indexOf(Math.floor(m[1] / 100)) >= 0 ? 0 : 1;
    }
    var oa = opens(a), ob = opens(b);
    if (oa !== ob) return oa - ob;
    return (a.due || 0) - (b.due || 0);
  }

  // ---- Plant Supervisor --------------------------------------------------
  function homePlantSup(p) {
    const cur = window.DB.step();
    const testsLeft = window.DB.of('test').filter(function (t) {
      return window.ACCESS.deptOf(t) === 'operations' && t.state !== 'Accepted';
    }).length;
    const snagsCount = supSnagsCount('operations');
    const testsCount = supTestsCount('operations');
    const filesCount = supFilesCount('operations');
    const readingsCount = 2;

    return '' +
      '  <div class="big-stat"><b>' + testsLeft + '</b><span>tests left</span></div>' +
      '  <div class="pic">' + window.BUILDING.fourCells(cur) + '</div>' +
      folderTabs('plant', [
        { id: 'snags',    label: 'Snags',    n: snagsCount, state: snagsCount ? 'late' : '' },
        { id: 'tests',    label: 'Tests',    n: testsCount, state: testsCount ? 'late' : '' },
        { id: 'plant',    label: 'Plant',    n: 0 },
        { id: 'readings', label: 'Readings', n: readingsCount, state: readingsCount ? 'late' : '' },
        { id: 'team',     label: 'Team',     n: 0 },
        { id: 'files',    label: 'Files',    n: filesCount }
      ]) +
      renderNext(plantSupNext(p), 'plant');
  }
  function plantSupNext(p) {
    var out = [];
    // Fire pump test (Retest) — the failed one
    window.DB.of('test').forEach(function (t) {
      if (window.ACCESS.deptOf(t) !== 'operations') return;
      if (t.state === 'Failed') out.push(nextRow({ record: t, label: t.name, sub: 'Retest', button: null, open: t.id }));
    });
    // Water meter (Read)
    window.PROPERTY.meters.forEach(function (m) {
      out.push(nextRow({ record: null, label: m.name, sub: 'Read', button: null }));
    });
    // STP blower (Assign)
    window.DB.of('snag').forEach(function (s) {
      if (window.ACCESS.deptOf(s) !== 'operations') return;
      if (s.state === 'New') out.push(nextRow({ record: s, label: snagTitle(s), sub: 'Assign', button: 'Assign', open: s.id }));
    });
    return out.slice(0, 3).join('');
  }

  // ---- Technician --------------------------------------------------------
  function homeTech(p) {
    // Technician's Tasks + big card = snags/tests ASSIGNED to this tech.
    // Reporter visibility is a separate "state of what you reported" view;
    // it does not land in Tasks. (6_Technician/PROMPT.md)
    const mine = window.DB.of('snag').concat(window.DB.of('test')).filter(function (r) {
      return r.person === p.id && !window.GATES_LOGIC.done(r);
    });
    mine.sort(function (a, b) { return (a.due || 0) - (b.due || 0); });
    const first = mine[0];
    if (!first) {
      return '<div class="big-stat"><b>0</b><span>tasks</span></div>' +
             folderTabs('tech', [{ id: 'tasks', label: 'Tasks', n: 0 }, { id: 'done', label: 'Done', n: 0 }]);
    }
    const big = first.type === 'snag' ? placeLabel(first.place).replace('Room ', '') : first.name;
    const sub = first.type === 'snag' ? (sysShort(first.system).split(' ')[0] + ' ' + first.problem.toLowerCase()) : 'Test';
    const next = mine.slice(1).map(function (r) {
      return nextRow({ record: r, label: itemLabel(r), sub: (r.type === 'snag' ? sysShort(r.system).split(' ')[0] : r.name), button: null, open: r.id });
    }).join('');

    var btn = '';
    if (first.type === 'snag') {
      if (first.state === 'Assigned') btn = '<button class="big-btn" data-move="Start" data-id="' + first.id + '">Start</button>';
      else if (first.state === 'In Progress') btn = '<button class="big-btn" data-move="Done" data-id="' + first.id + '">Done</button>';
      else if (first.state === 'Waiting') btn = '<button class="big-btn" data-move="Resume" data-id="' + first.id + '">Resume</button>';
    }
    var picRoom = (first.type === 'snag' && /^room-/.test(first.place)) ? first.place : null;

    return '' +
      '  <div class="big-stat"><b>' + esc(big) + '</b><span>' + esc(sub) + '</span></div>' +
      (picRoom ? '<div class="pic">' + window.BUILDING.singleRoom(picRoom) + '</div>' : '') +
      '  <div class="tech-card">' +
      '    <div class="tech-card-place">' + esc(placeLabel(first.place || '')) + '</div>' +
      '    <div class="tech-card-sub">' + esc(sub) + ' · ' + esc(dueText(first.due)) + '</div>' +
      btn +
      '  </div>' +
      folderTabs('tech', [
        { id: 'tasks', label: 'Tasks', n: mine.length },
        { id: 'done',  label: 'Done',  n: 0 }
      ]) +
      renderNext(next, 'tech');
  }

  // ---- Admin Assistant ----------------------------------------------------
  function homeAdmin(p) {
    const cur = window.DB.step();
    const latePermits = window.DB.of('permit').filter(function (x) {
      var d = window.DB.daysFromToday(x.due);
      return x.state !== 'Checked' && x.state !== 'Not needed' && d < 0;
    }).length;
    const permitsCount = window.DB.of('permit').filter(function (x) {
      if (x.state === 'Checked' || x.state === 'Not needed' || x.canWait) return false;
      var d = window.DB.daysFromToday(x.due);
      return x.critical || d < 0;
    }).length;
    const purCount  = window.DB.of('purchase').filter(function (x) { return x.state === 'Approved'; }).length;
    const peopleCount = window.DB.of('post').filter(function (x) {
      if (x.state === 'Trained' || x.canWait) return false;
      var d = window.DB.daysFromToday(x.due);
      return d < 0;
    }).length;
    const filesCount = window.DB.of('file').filter(function (x) { return x.state === 'Checked'; }).length;

    return '' +
      '  <div class="big-stat"><b>' + latePermits + '</b><span>late permit' + (latePermits === 1 ? '' : 's') + '</span></div>' +
      '  <div class="pic">' + window.BUILDING.threeSlips(cur) + '</div>' +
      folderTabs('admin', [
        { id: 'permits',    label: 'Permits',    n: permitsCount, state: permitsCount ? 'blocker' : '' },
        { id: 'purchasing', label: 'Purchasing', n: purCount },
        { id: 'people',     label: 'People',     n: peopleCount, state: peopleCount ? 'late' : '' },
        { id: 'memos',      label: 'Memos',      n: 0 },
        { id: 'files',      label: 'Files',      n: filesCount }
      ]) +
      renderNext(adminNext(p), 'admin');
  }
  function adminNext(p) {
    var out = [];
    window.DB.of('permit').forEach(function (x) {
      if (x.state !== 'Checked' && x.state !== 'Not needed') {
        var d = window.DB.daysFromToday(x.due);
        if (d < 0) out.push(nextRow({ record: x, label: x.name, sub: 'Open', button: null, open: x.id }));
      }
    });
    window.DB.of('purchase').forEach(function (x) {
      if (x.state === 'Approved') out.push(nextRow({ record: x, label: x.item, sub: 'Order', button: null, open: x.id }));
    });
    window.DB.of('file').forEach(function (x) {
      if (x.state === 'Checked') out.push(nextRow({ record: x, label: x.name, sub: 'File', button: null, open: x.id }));
    });
    return out.slice(0, 3).join('');
  }

  // ---- shared bits --------------------------------------------------------
  function folderTabs(scope, folders) {
    return '<ul class="folders" data-scope="' + scope + '">' + folders.map(function (f) {
      var tabClass = 'folder' + (f.n ? ' has-n' : '') + (f.state ? ' state-' + f.state : '');
      return '<li class="' + tabClass + '">' +
        '<button data-go="' + (f.go || 'folder') + '" data-folder="' + f.id + '">' +
        '<span class="folder-label">' + esc(f.label) + '</span>' +
        (f.n ? '<span class="folder-n">' + f.n + '</span>' : '') +
        '</button></li>';
    }).join('') + '</ul>';
  }
  function nextRow(opts) {
    var btn = '';
    if (opts.button) {
      btn = '<button class="row-btn" data-move="' + opts.button + '" data-id="' + opts.record.id + '">' + opts.button + '</button>';
    } else if (opts.go) {
      btn = '<button class="row-arrow" ' + opts.go + ' aria-label="Open ' + esc(opts.label) + '">' + iconSvg('arrow') + '</button>';
    } else if (opts.record) {
      btn = '<button class="row-arrow" data-go="record" data-id="' + opts.record.id + '" aria-label="Open">' + iconSvg('arrow') + '</button>';
    } else {
      btn = '<span class="row-arrow row-arrow--none">' + iconSvg('arrow') + '</span>';
    }
    return '<li class="next-row">' +
      '<span class="row-dot"></span>' +
      '<div class="row-text"><div class="row-label">' + esc(opts.label) + '</div><div class="row-sub">' + esc(opts.sub) + '</div></div>' +
      btn + '</li>';
  }
  function renderNext(itemsHtml, scope) {
    if (!itemsHtml) return '<ul class="next" data-scope="' + scope + '"><li class="empty">Nothing waiting here</li></ul>';
    return '<ul class="next" data-scope="' + scope + '">' + itemsHtml + '</ul>';
  }

  // ---- Folder screen ------------------------------------------------------
  function folder(positionId, folderId) {
    const p = window.DB.person();
    if (!window.ACCESS.opens(p, folderId)) return noAccess();
    if (window.ACCESS.runsApp(p) && window.OWNER.has(folderId)) return window.OWNER.folder(folderId);
    if (folderId === 'rooms' && window.ACCESS.runsApp(p)) return roomsScreen(positionId);
    const posDef = POSITIONS.find(function (x) { return x.id === positionId; });
    const title = posDef ? (posDef.label + ' · ' + capitalize(folderId)) : folderId;

    // Build the list for this folder
    var rows = folderList(p, positionId, folderId);
    var isSummary = rows.length === 1 && rows[0]._summary;
    var listHtml = isSummary ? '' : (rows.length ? rows.map(function (r) { return rowFor(r); }).join('') :
      '<li class="empty">Nothing waiting here</li>');
    var summaryHtml = isSummary ? summaryBlock() : '';

    // Which record type (if any) this folder can "Add" to, and may the person add?
    var addType = folderAddType(folderId);
    var canAdd = addType && addableBy(p, addType);
    var addFab = canAdd ?
      '<button class="add-fab" data-add="' + addType + '">+ Add ' + addLabel(addType) + '</button>' : '';

    return '' +
      '<div class="screen folder-screen">' +
      safetyBanner() +
      '  <header class="band band--dark">' +
      '    <button class="back" data-go="home" data-pos="' + positionId + '" aria-label="Back to home">←</button>' +
      '    <h1>' + esc(title) + '</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      (isSummary ? summaryHtml : '<ul class="list">' + listHtml + '</ul>') +
      (folderId === 'snags' && rows.length ? '<div class="owner-foot"><button class="action-btn action-btn--soft share-list" data-share="snags">Share list</button></div>' : '') +
      addFab +
      '  <button class="report-fab" data-go="report">' + iconSvg('tool') + ' Report</button>' +
      '</div>';
  }

  // Which record type each folder adds, when it adds anything. Null = read-only / derived.
  function folderAddType(folderId) {
    var map = { files: 'file', permits: 'permit', purchasing: 'purchase', people: 'post', team: 'post', memos: 'memo', decisions: 'decision' };
    return map[folderId] || null;
  }
  function addLabel(type) {
    return { file: 'file', permit: 'permit', purchase: 'purchase', post: 'post', memo: 'memo', decision: 'decision' }[type] || type;
  }
  function addableBy(p, type) {
    if (!p) return false;
    var entry = (window.MOVES_BY_TYPE[type] || []).find(function (m) { return m.from === null; });
    if (!entry) return false;
    return window.ACCESS.runsApp(p) || entry.who.indexOf(p.position) >= 0 || entry.who.indexOf('*') >= 0;
  }

  function summaryBlock() {
    // Chief's Summary — one-page figures made from records, nothing typed.
    var stepObj = window.DB.step();
    var gates = window.GATES.map(function (g) { return window.GATES_LOGIC.gateState(g.id, stepObj); });
    var blockers = window.GATES_LOGIC.allBlockers().length;
    var late = window.GATES_LOGIC.allLate().length;
    var rooms = window.GATES_LOGIC.gateState('rooms', stepObj);  // counts follow the step (02 section 5)
    var permitsBlocked = window.DB.of('permit').filter(function (x) {
      if (x.state === 'Checked' || x.state === 'Not needed') return false;
      return x.critical || window.DB.daysFromToday(x.due) < 0;
    }).length;
    var decisionsOut = window.DB.of('decision').filter(function (d) { return d.state === 'Waiting'; }).length;

    return '' +
      '<div class="summary">' +
      '  <div class="summary-headline">' +
      '    <div class="summary-big">' + dayCount(stepObj) + '</div>' +
      '    <div class="summary-sub">' + esc(stepName(stepObj)) + '</div>' +
      '  </div>' +
      '  <div class="summary-grid">' +
      '    <div class="summary-cell"><div class="summary-n">' + rooms.x + '/' + rooms.y + '</div><div class="summary-l">Rooms released</div></div>' +
      '    <div class="summary-cell summary-cell--warn"><div class="summary-n">' + blockers + '</div><div class="summary-l">Blockers</div></div>' +
      '    <div class="summary-cell"><div class="summary-n">' + late + '</div><div class="summary-l">Late items</div></div>' +
      '    <div class="summary-cell"><div class="summary-n">' + permitsBlocked + '</div><div class="summary-l">Permits waiting</div></div>' +
      '    <div class="summary-cell"><div class="summary-n">' + decisionsOut + '</div><div class="summary-l">Decisions out</div></div>' +
      '  </div>' +
      '  <h3>Ten gates</h3>' +
      '  <ul class="summary-gates">' +
         window.GATES.map(function (g, i) {
           var s = gates[i];
           return '<li><span class="g-dot g-' + s.state.toLowerCase().replace(' ','-') + '"></span>' +
                  '<span class="g-name">' + g.name + '</span>' +
                  '<span class="g-stats">' + s.x + '/' + s.y + ' · ' + s.state + '</span></li>';
         }).join('') +
      '  </ul>' +
      '  <div class="summary-note">Made from records. Nothing is typed here. Printed one page.</div>' +
      '</div>';
  }
  function capitalize(s) { return s ? s[0].toUpperCase() + s.slice(1) : s; }

  function folderList(p, positionId, folderId) {
    const seesIt = function (r) { return window.ACCESS.sees(p, r); };
    var arr = [];
    if (folderId === 'problems') {
      var blockers = window.GATES_LOGIC.allBlockers().map(function (b) { return b.item; });
      var late = window.GATES_LOGIC.allLate().map(function (b) { return b.item; });
      arr = blockers.concat(late);
    } else if (folderId === 'decisions') {
      arr = window.DB.of('decision').filter(function (d) { return d.state === 'Waiting'; });
    } else if (folderId === 'summary') {
      return [{ _summary: true }];
    } else if (folderId === 'snags') {
      arr = window.DB.of('snag').filter(seesIt).filter(function (s) { return s.state !== 'Closed'; });
    } else if (folderId === 'tests') {
      arr = window.DB.of('test').filter(seesIt).filter(function (t) { return t.state !== 'Accepted'; });
    } else if (folderId === 'rooms') {
      arr = window.DB.of('room').concat(window.DB.of('area')).filter(seesIt);
    } else if (folderId === 'plant') {
      arr = plantList().map(function (pl) {
        var open = window.DB.of('snag').filter(function (s) { return s.place === pl.id && s.state !== 'Closed'; }).length;
        return { id: pl.id, type: 'machine', name: pl.name, state: [open ? open + ' open' : '', punchlistLine(pl.id)].filter(Boolean).join(' · ') };
      });
    } else if (folderId === 'readings') {
      arr = window.PROPERTY.meters.map(function (m) { return { id: m.id, type: 'meter', name: m.name, state: 'Due ' + m.due }; });
    } else if (folderId === 'team') {
      arr = window.DB.of('post').filter(seesIt).filter(function (x) { return x.state !== 'Trained'; });
    } else if (folderId === 'files') {
      arr = window.DB.of('file').filter(function (f) {
        if (positionId === 'maintenance-supervisor') return f.dept === 'maintenance' && f.state !== 'Filed';
        if (positionId === 'plant-supervisor')       return f.dept === 'operations'  && f.state !== 'Filed';
        return f.state !== 'Filed';
      });
    } else if (folderId === 'verify') {
      arr = window.DB.of('snag').filter(function (s) { return s.state === 'Verified'; })
        .concat(window.DB.of('test').filter(function (t) { return t.state === 'Passed'; }))
        .concat(window.DB.of('room').filter(function (r) { return r.state === 'Ready for Inspection'; }))
        .concat(window.DB.of('area').filter(function (a) { return a.state === 'Ready for Inspection'; }));
    } else if (folderId === 'operations') {
      arr = window.DB.all().filter(seesIt).filter(function (r) { return (r.type === 'snag' || r.type === 'test' || r.type === 'file') && window.ACCESS.deptOf(r) === 'operations' && !window.GATES_LOGIC.done(r); });
    } else if (folderId === 'maintenance') {
      arr = window.DB.all().filter(seesIt).filter(function (r) { return (r.type === 'snag' || r.type === 'test' || r.type === 'room' || r.type === 'file') && window.ACCESS.deptOf(r) === 'maintenance' && !window.GATES_LOGIC.done(r); });
    } else if (folderId === 'admin') {
      arr = window.DB.all().filter(seesIt).filter(function (r) { return (r.type === 'permit' || r.type === 'purchase' || r.type === 'file' || r.type === 'post') && !window.GATES_LOGIC.done(r); });
    } else if (folderId === 'approvals') {
      var limit = window.PROPERTY.purchaseLimit;
      arr = window.DB.of('purchase').filter(function (x) { return x.state === 'Requested' && (x.cost || 0) <= limit; })
        .concat(window.DB.of('permit').filter(function (x) { return x.state === 'Issued' || x.state === 'To confirm'; }));
    } else if (folderId === 'permits') {
      arr = window.DB.of('permit').filter(function (x) { return x.state !== 'Checked' && x.state !== 'Not needed'; });
    } else if (folderId === 'purchasing') {
      arr = window.DB.of('purchase');
    } else if (folderId === 'people') {
      arr = window.DB.of('post').filter(function (x) { return x.state !== 'Trained'; });
    } else if (folderId === 'memos') {
      arr = window.DB.of('memo').filter(function (m) { return m.state === 'Posted'; });
    } else if (folderId === 'turnover') {
      // Shift turnover is one record per handover; slice 5 uses a derived pass-the-baton row + released-rooms list.
      var crit = window.DB.of('snag').filter(function (s) { return s.critical && s.state !== 'Closed'; }).length;
      var toVerify = window.DB.of('snag').filter(function (s) { return s.state === 'Verified'; }).length +
                     window.DB.of('test').filter(function (t) { return t.state === 'Passed'; }).length;
      arr = [
        { id: 'turnover-crit',   type: 'turnover', name: 'Open critical snags',     state: crit + ' open' },
        { id: 'turnover-verify', type: 'turnover', name: 'Waiting for your Check or Close', state: toVerify + ' waiting' },
        { id: 'turnover-memo',   type: 'turnover', name: 'Latest memos',            state: window.DB.of('memo').filter(function (m) { return m.state === 'Posted'; }).length + ' posted' }
      ];
    } else if (folderId === 'readings') {
      arr = window.PROPERTY.meters.map(function (m) {
        var reading = window.DB.of('reading').filter(function (r) { return r.meter === m.id; }).slice(-1)[0];
        return { id: m.id, type: 'meter', name: m.name, state: reading ? ('Last ' + reading.value + ' · ' + reading.at.slice(0,10)) : ('Due ' + m.due) };
      });
    } else if (folderId === 'tasks') {
      arr = window.DB.of('snag').concat(window.DB.of('test')).filter(function (r) { return r.person === p.id && !window.GATES_LOGIC.done(r); });
    } else if (folderId === 'done') {
      arr = window.DB.of('snag').concat(window.DB.of('test')).filter(function (r) { return r.person === p.id && window.GATES_LOGIC.done(r); });
    }
    // Order: blockers > late > open > oldest due
    arr.sort(function (a, b) {
      if (!a.due && !b.due) return 0;
      return (a.due || 0) - (b.due || 0);
    });
    return arr;
  }
  function rowFor(r) {
    if (r._summary) return '<li class="summary-row">The Summary is made from records. Nothing is typed here.</li>';
    var label = itemLabel(r);
    var sub = r.type === 'snag'     ? snagSubline(r) :
              r.type === 'test'     ? r.state :
              r.type === 'room'     ? ('Floor ' + r.floor + ' · ' + r.state) :
              r.type === 'area'     ? r.state :
              r.type === 'permit'   ? (r.office + ' · ' + r.state) :
              r.type === 'file'     ? ((r.dept || '') + ' · ' + r.state) :
              r.type === 'post'     ? ((r.team || '') + ' · ' + r.state) :
              r.type === 'purchase' ? ((r.item ? r.item + ' · ' : '') + r.state) :
              r.type === 'memo'     ? r.body :
              r.type === 'decision' ? r.state :
              r.state || '';
    // Stub rows (machines/meters/turnover) have no record card to open — show a disabled arrow.
    var hasRecord = ['snag','test','room','area','permit','file','post','purchase','memo','decision'].indexOf(r.type) >= 0;
    var btn = r.type === 'machine' ?
      '<button class="row-arrow" data-go="place" data-id="' + r.id + '" data-folder="plant" aria-label="Open ' + esc(label) + '">' + iconSvg('arrow') + '</button>' :
      hasRecord ?
      '<button class="row-arrow" data-go="record" data-id="' + r.id + '">' + iconSvg('arrow') + '</button>' :
      '<span class="row-arrow row-arrow--stub" aria-hidden="true">' + iconSvg('arrow') + '</span>';
    return '<li class="list-row"><div class="row-text"><div class="row-label">' + esc(label) + '</div><div class="row-sub">' + esc(sub) + '</div></div>' + btn + '</li>';
  }

  // ---- Record card --------------------------------------------------------
  function record(id, backPos, backFolder) {
    const r = window.DB.byId(id);
    const p = window.DB.person();
    if (!r || !window.ACCESS.sees(p, r)) return noAccess();
    var buttons = recordButtons(r, p);
    var hist = (r.history || []).slice(-6).reverse().map(function (h) {
      var who = ((window.DB.personById(h.by) || {}).name || h.by || '-') + (h.via ? ' (App Owner)' : '') + (h.same ? ' (same person)' : '');
      return '<li>' + esc(h.move || '') + ' → ' + esc(h.state || '-') + ' · ' + esc(who) + '</li>';
    }).join('');
    var sub = r.type === 'snag' ? (sysShort(r.system) + ' · ' + r.problem + (r.critical ? ' · Critical' : '')) :
              r.type === 'test' ? r.gate + ' · ' + (r.critical ? 'Critical' : '') :
              r.type === 'room' ? ('Floor ' + r.floor) : '';
    // Decisions, purchases and memos have no deadline state, only their own word.
    var gated = ['decision', 'purchase', 'memo'].indexOf(r.type) < 0;
    return '' +
      '<div class="screen record-screen">' +
      '  <header class="band band--dark">' +
      '    <button class="back" data-go="' + (backFolder ? 'folder' : 'home') + '" data-pos="' + esc(backPos || '') + '" data-folder="' + esc(backFolder || '') + '" aria-label="Back">←</button>' +
      '    <h1>' + esc(itemLabel(r)) + '</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <div class="record-body">' +
      '    <div class="record-sub">' + esc(sub) + '</div>' +
      '    <div class="record-state">' + (gated ? badge(standing(r)) + ' · ' : '') + esc(r.state) + (r.dueOn && gated && !window.GATES_LOGIC.done(r) ? ' · ' + dueText(r.due) : '') + '</div>' +
      (r.type === 'room' || r.type === 'area' ? punchlistBlock(placeOf(r.id), backPos, backFolder) + openSnagsBlock(r.id, backPos) : '') +
      (r.note ? '<p class="record-note">' + esc(r.note) + '</p>' : '') +
      ((r.photo || r.photoAfter || r.copy) ? '<div class="record-photos">' + photoHtml(r.photo, 'Before') + photoHtml(r.photoAfter, 'After') + photoHtml(r.copy, 'Copy') + '</div>' : '') +
      '    <div class="record-actions">' + buttons + '</div>' +
      '    <h3>History</h3>' +
      '    <ul class="record-history">' + hist + '</ul>' +
      '  </div>' +
      '</div>';
  }

  // ---- Rooms by floor, for the owner --------------------------------------
  var roomsFloor = null;
  function roomsScreen(positionId) {
    var floors = window.PROPERTY.floors;
    if (roomsFloor === null) roomsFloor = String(window.PROPERTY.steps[0].floors[0]);
    var list = roomsFloor === 'areas' ? window.DB.of('area') : window.DB.of('room').filter(function (r) { return String(r.floor) === roomsFloor; });
    var openBy = {};
    window.DB.of('snag').forEach(function (s) { if (s.state !== 'Closed') openBy[s.place] = Math.max(openBy[s.place] || 0, s.critical ? 2 : 1); });
    var chip = function (id, label) { return '<button class="pl-chip' + (roomsFloor === id ? ' pl-chip--on' : '') + '" data-floor="' + id + '" aria-pressed="' + (roomsFloor === id) + '">' + label + '</button>'; };
    return '<div class="screen folder-screen rooms-screen">' +
      '  <header class="band band--dark"><button class="back" data-go="home" data-pos="' + esc(positionId) + '" aria-label="Back to home">←</button><h1>Rooms</h1><span class="sample-tag">Sample</span></header>' +
      '  <div class="pl-chips">' + floors.map(function (f) { return chip(String(f), 'F' + f); }).join('') + chip('areas', 'Areas') + '</div>' +
      '  <p class="rooms-count">' + list.filter(function (r) { return r.state === 'Released'; }).length + '/' + list.length + ' released</p>' +
      '  <ul class="room-tiles">' + list.map(function (r) {
        var o = openBy[r.id] || 0;
        var says = o === 2 ? 'Critical' : o ? 'Snags' : r.state === 'Released' ? 'Released' : r.state === 'Ready for Inspection' ? 'Ready' : r.state === 'Repair In Progress' ? 'Fixing' : 'To inspect';
        return '<li><button class="room-tile room-tile--' + (o === 2 ? 'critical' : o ? 'open' : r.state === 'Released' ? 'done' : 'todo') + '" data-go="record" data-id="' + r.id + '" data-folder="rooms"><b>' + esc(r.number || r.name) + '</b><span>' + says + '</span></button></li>';
      }).join('') + '</ul>' +
      '  <button class="report-fab" data-go="report">' + iconSvg('tool') + ' Report</button></div>';
  }
  function setFloor(id) { roomsFloor = id; }

  // ---- One machine: its punchlist and its snags ---------------------------
  function placeScreen(id, backPos, backFolder) {
    var place = placeOf(id);
    if (!window.ACCESS.seesPlace(window.DB.person(), place)) return noAccess();
    if (place.record && place.set === place.record.type) return record(id, backPos, backFolder);
    return '<div class="screen record-screen">' +
      '  <header class="band band--dark"><button class="back" data-go="folder" data-pos="' + esc(backPos || '') + '" data-folder="' + esc(backFolder || 'plant') + '" aria-label="Back">←</button><h1>' + esc(place.name) + '</h1><span class="sample-tag">Sample</span></header>' +
      '  <div class="record-body">' + punchlistBlock(place, backPos, backFolder || 'plant') + openSnagsBlock(id, backPos) + '</div>' +
      '  <button class="report-fab" data-go="report">' + iconSvg('tool') + ' Report</button></div>';
  }
  function openSnagsBlock(id, backPos) {
    var p = window.DB.person();
    var open = window.DB.of('snag').filter(function (s) { return s.place === id && s.state !== 'Closed' && window.ACCESS.sees(p, s); });
    if (!open.length) return '';
    return '<h3>Open snags</h3><ul class="list list--flush">' + open.map(function (s) {
      return '<li class="list-row"><div class="row-text"><div class="row-label">' + esc(s.problem) + '</div><div class="row-sub">' + esc((s.critical ? 'Critical · ' : '') + s.state) + '</div></div><button class="row-arrow" data-go="record" data-id="' + s.id + '" data-folder="snags" aria-label="Open ' + esc(s.problem) + '">' + iconSvg('arrow') + '</button></li>';
    }).join('') + '</ul>';
  }

  // ---- Punchlist block on a room, area or machine -------------------------
  // Build 5 called the place `roomId`; it is kept, so old punchlists still open.
  function punchlistsOf(placeId) { return window.DB.of('punchlist').filter(function (p) { return p.roomId === placeId; }); }
  function punchlistLine(placeId) {
    var pl = punchlistsOf(placeId).pop();
    if (!pl) return 'Not inspected';
    var c = punchlistCounts(pl);
    return pl.state === 'Complete' ? 'Inspected, ' + c.fail + ' fail' : c.verdicts + '/' + c.total + ' checked';
  }
  function punchlistBlock(place, backPos, backFolder) {
    var all = punchlistsOf(place.id);
    var inProgress = all.find(function (p) { return p.state === 'In progress'; });
    var completed  = all.filter(function (p) { return p.state === 'Complete'; });
    var header = '<h3 class="pl-head">Pre-opening punchlist</h3>';
    var body = '';
    if (inProgress) {
      var counts = punchlistCounts(inProgress);
      body = '<a class="pl-link pl-link--resume" href="#!punchlist/' + esc(inProgress.id) + '/' + esc(backPos || '') + '/' + esc(backFolder || '') + '">' +
        'Resume punchlist · ' + counts.verdicts + '/' + counts.total + ' answered' +
        (counts.fail ? ' · ' + counts.fail + ' fail' : '') +
      '</a>';
    } else {
      body = '<button class="action-btn pl-start" data-pl-start="' + esc(place.id) + '" data-pos="' + esc(backPos || '') + '" data-folder="' + esc(backFolder || '') + '">Start punchlist</button>';
    }
    if (completed.length) {
      var past = completed.slice(-3).reverse().map(function (p) {
        var c = punchlistCounts(p);
        var who = ((window.PEOPLE.find(function (x) { return x.id === p.inspector; }) || {}).name) || p.inspector || '-';
        return '<li><a href="#!punchlist/' + esc(p.id) + '/' + esc(backPos || '') + '/' + esc(backFolder || '') + '">' +
          esc(who) + ' · ' + c.pass + ' pass · ' + c.fail + ' fail · ' + c.na + ' N/A' +
        '</a></li>';
      }).join('');
      body += '<ul class="pl-history">' + past + '</ul>';
    }
    return '<div class="pl-block">' + header + body + '</div>';
  }

  function punchlistCounts(pl) {
    var results = pl.results || {};
    var n = { total: 0, verdicts: 0, pass: 0, fail: 0, na: 0 };
    checksOf(pl).forEach(function (g) { g.items.forEach(function (it) {
      var v = (results[it.key] || {}).verdict;
      n.total++;
      if (v) n.verdicts++;
      if (v === 'Pass') n.pass++; else if (v === 'Fail') n.fail++; else if (v === 'N/A') n.na++;
    }); });
    return n;
  }

  // ---- Punchlist form screen ---------------------------------------------
  var plGroup = {};                                  // the trade shown, per punchlist
  function setGroup(id, group) { plGroup[id] = group; }
  function punchlistScreen(id, backPos, backFolder) {
    var pl = window.DB.byId(id);
    var place = pl && placeOf(pl.roomId);
    if (!window.ACCESS.seesPlace(window.DB.person(), place)) return noAccess();
    var isPlant = !(place.record && place.set === place.record.type);
    var c = punchlistCounts(pl);
    var isDone = pl.state === 'Complete';
    var canComplete = !isDone && c.verdicts === c.total;
    var groups = checksOf(pl);
    var show = groups.some(function (g) { return g.group === plGroup[id]; }) ? plGroup[id] : 'All';

    var chips = ['All'].concat(groups.map(function (g) { return g.group; })).map(function (name) {
      var items = name === 'All' ? [] : groups.find(function (g) { return g.group === name; }).items;
      var left = items.filter(function (it) { return !((pl.results || {})[it.key] || {}).verdict; }).length;
      return '<button class="pl-chip' + (name === show ? ' pl-chip--on' : '') + '" data-pl-group="' + esc(name) + '" data-pl="' + esc(id) + '" aria-pressed="' + (name === show) + '">' + esc(name) + (left && !isDone ? ' ' + left : '') + '</button>';
    }).join('');

    var groupsHtml = groups.filter(function (g) { return show === 'All' || g.group === show; }).map(function (g) {
      var rows = g.items.map(function (it) {
        var res = (pl.results || {})[it.key] || {};
        var v = res.verdict;
        var dis = isDone ? ' disabled' : '';
        var at = ' data-pl="' + esc(pl.id) + '" data-item="' + esc(it.key) + '"';
        var btn = function (label, cls) {
          return '<button class="pl-v pl-v--' + cls + (v === label ? ' pl-v--on' : '') + '" data-pl-verdict="' + esc(pl.id) + '" data-item="' + esc(it.key) + '" data-value="' + label + '" aria-pressed="' + (v === label) + '"' + dis + '>' + label + '</button>';
        };
        var snag = res.snagId && window.DB.byId(res.snagId);
        var reading = it.read && v && v !== 'N/A'
          ? '<input class="pl-note pl-reading" data-pl-value' + at + ' aria-label="Reading, ' + esc(it.label) + '" placeholder="Reading and unit" value="' + esc(res.value || '') + '"' + dis + '/>' : '';
        var fail = v === 'Fail'
          ? '<textarea class="pl-note" data-pl-note="' + esc(pl.id) + '" data-item="' + esc(it.key) + '" aria-label="What is wrong, ' + esc(it.label) + '" placeholder="What is wrong?"' + dis + '>' + esc(res.note || '') + '</textarea>' +
            (snag ? '<div class="pl-fail-row">' +
              (isDone || snag.state === 'Closed' ? '' :
                '<button class="pl-small" data-pl-photo="' + esc(snag.id) + '">' + (snag.photo ? 'Change photo' : 'Add photo') + '</button>' +
                '<button class="pl-small' + (snag.critical ? ' pl-small--on' : '') + '" data-pl-critical="' + esc(snag.id) + '" aria-pressed="' + !!snag.critical + '">Critical</button>') +
              '<a class="pl-small" href="#!record/' + esc(snag.id) + '/' + esc(backPos || '') + '/snags">Snag: ' + esc(snag.state) + '</a></div>' +
              (snag.photo ? '<div class="pl-thumb">' + photoHtml(snag.photo, 'Before') + '</div>' : '') : '')
          : '';
        return '<li class="pl-item pl-item--' + (v ? v.toLowerCase().replace('/', '-') : 'open') + '">' +
          '<div class="pl-item-label"><b>' + esc(it.label) + '</b></div>' +
          '<div class="pl-v-group">' + btn('Pass', 'pass') + btn('Fail', 'fail') + btn('N/A', 'na') + '</div>' +
          reading + fail +
        '</li>';
      }).join('');
      return '<section class="pl-cat"><h2 class="pl-cat-head">' + esc(g.group) + '</h2><ul class="pl-items">' + rows + '</ul></section>';
    }).join('');

    var addRow = isDone ? '' :
      '<div class="pl-add">' +
        '<input class="pl-add-input" placeholder="Add a check" aria-label="Add a check" data-pl-add-input="' + esc(pl.id) + '"/>' +
        '<button class="pl-add-btn" data-pl-add="' + esc(pl.id) + '" aria-label="Add this check">+</button>' +
      '</div>';

    var completeBtn = isDone
      ? '<div class="pl-complete-badge">Complete: ' + c.pass + ' pass · ' + c.fail + ' fail · ' + c.na + ' N/A</div>'
      : '<button class="pl-complete" data-pl-complete="' + esc(pl.id) + '" data-pos="' + esc(backPos || '') + '" data-folder="' + esc(backFolder || '') + '"' + (canComplete ? '' : ' disabled') + '>' + (canComplete ? 'Mark complete' : (c.total - c.verdicts) + ' left') + '</button>';

    return '' +
      '<div class="screen punchlist-screen">' +
      '  <header class="band band--dark">' +
      '    <button class="back" data-go="' + (isPlant ? 'place' : 'record') + '" data-id="' + esc(place.id) + '" data-pos="' + esc(backPos || '') + '" data-folder="' + esc(backFolder || '') + '" aria-label="Back">←</button>' +
      '    <h1>' + esc(place.name) + '</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <div class="pl-chips">' + chips + '</div>' +
      '  <div class="pl-summary">' +
      '    <span class="pl-sum pl-sum--pass">' + c.pass + ' pass</span>' +
      '    <span class="pl-sum pl-sum--fail">' + c.fail + ' fail</span>' +
      '    <span class="pl-sum pl-sum--na">' + c.na + ' N/A</span>' +
      '    <span class="pl-sum pl-sum--open">' + (c.total - c.verdicts) + ' open</span>' +
      '  </div>' +
      '  <div class="pl-body">' + groupsHtml + addRow + '</div>' +
      '  <div class="pl-footer">' + completeBtn + '</div>' +
      '</div>';
  }

  // The open snags as a table another person can read or paste in a sheet.
  function snagsCsv() {
    var p = window.DB.person();
    var cell = function (v) {
      v = String(v == null ? '' : v);
      if (/^[=+\-@\t\r]/.test(v)) v = "'" + v;              // a sheet would run it as a formula
      return '"' + v.replace(/"/g, '""') + '"';
    };
    var rows = window.DB.of('snag').filter(function (s) { return s.state !== 'Closed' && window.ACCESS.sees(p, s); }).map(function (s) {
      return [s.id, placeLabel(s.place), (window.SYSTEMS[s.system] || {}).name || s.system, s.problem, s.note || '', s.critical ? 'Yes' : 'No', s.state, s.dueOn || ''];
    });
    return [['No', 'Place', 'System', 'Problem', 'Note', 'Critical', 'State', 'Due']].concat(rows).map(function (r) { return r.map(cell).join(','); }).join('\n');
  }

  function recordButtons(r, p) {
    // Every button comes from the moves table — no button exists outside it.
    const btns = [];
    const entries = window.MOVES_BY_TYPE[r.type] || [];
    entries.forEach(function (m) {
      if (m.button === 'Report') return;              // report is the FAB, not a record-screen button
      if (window.ACCESS.moveFor(p, r, m.button) === m) btns.push(btnHtml(m.button, r.id));
    });
    // Can wait toggle (02 section 5) — never history, just a flag on the record.
    if (window.ACCESS.canDefer(p, r)) {
      var label = r.canWait ? "Can't wait" : 'Can wait';
      btns.push('<button class="action-btn action-btn--soft" data-canwait="' + r.id + '">' + label + '</button>');
    }
    if (btns.length === 0) return '<p class="muted">Waiting on someone else.</p>';
    return btns.join('');
  }
  function btnHtml(move, id) {
    return '<button class="action-btn" data-move="' + move + '" data-id="' + id + '">' + move + '</button>';
  }
  function noAccess() {
    var p = window.DB.person();
    return '<div class="screen"><header class="band band--dark">' +
      '<button class="back" data-go="home" data-pos="' + (p ? p.position : '') + '" aria-label="Back to home">←</button>' +
      '<h1>No access</h1><span class="sample-tag">Sample</span></header><p class="muted" style="padding:16px">This is not in your folders.</p></div>';
  }

  // ---- Report form --------------------------------------------------------
  function report(backPos) {
    const p = window.DB.person();
    // Place list: rooms (grouped by floor) + public areas + machines
    var rooms = window.DB.of('room').map(function (r) { return { id: r.id, label: 'Room ' + r.number }; });
    var areas = window.DB.of('area').map(function (a) { return { id: a.id, label: a.name }; });
    var machines = plantList().map(function (m) { return { id: m.id, label: m.name, system: m.system }; });
    var placeOpts = rooms.concat(areas).concat(machines).map(function (o) {
      return '<option value="' + o.id + '"' + (o.system ? ' data-system="' + o.system + '"' : '') + '>' + esc(o.label) + '</option>';
    }).join('');
    var sysOpts = Object.keys(window.SYSTEMS).map(function (k) {
      return '<option value="' + k + '">' + esc(window.SYSTEMS[k].name) + '</option>';
    }).join('');
    var problems = ['Leaking', 'Noisy', 'Not working', 'Not closing', 'Damaged', 'Missing', 'Not finished'];

    return '' +
      '<div class="screen report-screen">' +
      '  <header class="band band--dark">' +
      '    <button class="back" data-go="home" data-pos="' + (backPos || '') + '" aria-label="Back">←</button>' +
      '    <h1>Report a snag</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <form class="report-form" id="reportForm">' +
      '    <label class="tap"><span>Photo</span>' +
      '      <input type="file" accept="image/*" capture="environment" id="rp-photo" />' +
      '      <div class="tap-note">tap to take or pick</div>' +
      '    </label>' +
      '    <label class="tap"><span>Place</span>' +
      '      <select id="rp-place" required>' +
      '        <option value="">pick a room, area or machine</option>' + placeOpts +
      '      </select>' +
      '    </label>' +
      '    <label class="tap"><span>System</span>' +
      '      <select id="rp-system" required>' +
      '        <option value="">pick one</option>' + sysOpts +
      '      </select>' +
      '    </label>' +
      '    <div class="tap problem-group" role="radiogroup" aria-label="Problem">' +
      '      <span>Problem</span>' +
      '      <div class="chips">' +
      problems.map(function (pb) {
        return '<label class="chip"><input type="radio" name="rp-problem" value="' + pb + '" required /> ' + pb + '</label>';
      }).join('') +
      '      </div>' +
      '    </div>' +
      '    <label class="tap toggle"><span>Critical</span><input type="checkbox" id="rp-critical" /></label>' +
      '    <button type="submit" class="submit">Send</button>' +
      '  </form>' +
      '</div>';
  }

  // ---- Floors detail (slice 6, focus mode added in stage 6) -------------
  // One floor's grid is expanded at a time; the rest read as a one-line
  // header you can tap to focus. This keeps the whole-building drawing
  // at the top but stops the list below from being a very long scroll.
  // No real hotel photo (master prompt §9); the SVG is a generic
  // placeholder footprint.
  function floors(backPos) {
    var step = window.DB.step();
    var all = window.PROPERTY.floors.slice().sort(function (a, b) { return b - a; });
    var released = window.DB.of('room').filter(function (r) { return r.state === 'Released'; }).length;
    var total = window.DB.of('room').length;
    // Default focus: the top released floor (where the work is live).
    // If none is released, fall back to the first built floor, or the
    // top of the tower.
    var focus = focusFloor;
    if (focus === null || all.indexOf(focus) < 0) {
      var topReleased = null;
      all.slice().sort(function (a, b) { return a - b; }).forEach(function (f) {
        var rel = window.DB.of('room').filter(function (r) { return r.floor === f && r.state === 'Released'; }).length;
        if (rel > 0) topReleased = f;
      });
      focus = topReleased !== null ? topReleased
            : all.filter(function (f) { return window.PROPERTY.floorBuilt(f); })[0] || all[0];
    }
    var grids = all.map(function (fl) {
      var rooms = window.DB.of('room').filter(function (r) { return r.floor === fl; });
      var relCount = rooms.filter(function (r) { return r.state === 'Released'; }).length;
      var stage = window.PROPERTY.stageOf(fl);
      var stageName = stage < 0 ? 'Not built'
                    : (window.STAGES[stage] && window.STAGES[stage].label) || '';
      // Stage 7: "Show all" opens every floor at once. Otherwise the
      // focus-first layout from stage 6 stays — one expanded, rest in
      // one-line headers you can tap to switch focus.
      var isFocus = showAllFloors || (fl === focus);
      var cls = 'floor' + (isFocus ? ' is-focus' : ' is-collapsed');
      // The header is a button so taps switch focus. The floor name
      // keeps a heading-level-2 role via ARIA rather than a nested
      // <h2>, since h1-h6 are flow content and must not sit inside a
      // <button> per the HTML5 content model (stage 6 nit, 2026-12-27).
      return '<section class="' + cls + '" id="floor-' + fl + '">' +
        '<button type="button" class="floor-head" data-floor-focus="' + fl + '" aria-expanded="' + (isFocus ? 'true' : 'false') + '">' +
        '<span class="floor-title" role="heading" aria-level="2">Floor ' + fl + '</span>' +
        '<span class="floor-sub">' + relCount + '/' + rooms.length + ' released · ' + esc(stageName) + '</span>' +
        '</button>' +
        (isFocus ? window.BUILDING.floorGrid(fl) : '') +
        '</section>';
    }).join('');
    // The chip in the headline toggles between focus-first (one floor
    // expanded, the stage 6 default) and show-all (every floor open,
    // the stage 5 whole-tower view). The whole-tower mode is useful
    // for a walk-through or a hand-off; focus-first is the default
    // because it keeps the list to one screen on a phone.
    var chip = '<button type="button" class="chip floors-chip" data-floor-view-toggle ' +
      'aria-pressed="' + (showAllFloors ? 'true' : 'false') + '">' +
      (showAllFloors ? 'One floor' : 'Show all') + '</button>';
    return '' +
      '<div class="screen floors-screen">' +
      '  <header class="band band--dark">' +
      '    <button class="back" data-go="home" data-pos="' + esc(backPos || '') + '" aria-label="Back">←</button>' +
      '    <h1>All floors</h1>' +
      '    <span class="sample-tag">Sample</span>' +
      '  </header>' +
      '  <div class="floors-headline"><b>' + released + '/' + total + '</b> rooms released' + chip + '</div>' +
      '  <div class="floors-pic">' + window.BUILDING.fullBuilding({ step: step }) + '</div>' +
      '  <div class="floors-list">' + grids + '</div>' +
      '  <p class="floors-note">The drawing shows progress. It is not an engineering drawing.</p>' +
      '</div>';
  }
  function toggleShowAllFloors() { showAllFloors = !showAllFloors; }
  function setFocusFloor(fl) {
    if (fl === null || fl === undefined) { focusFloor = null; return; }
    var n = parseInt(fl, 10);
    focusFloor = isFinite(n) ? n : null;
  }

  return {
    loginScreen: loginScreen,
    buildingScreen: buildingScreen, positionScreen: positionScreen,
    home: home, folder: folder, record: record, report: report,
    floors: floors, punchlist: punchlistScreen, place: placeScreen, placeOf: placeOf, checksOf: checksOf,
    setGroup: setGroup, setFloor: setFloor, snagsCsv: snagsCsv,
    setSoloView: setSoloView, soloView: function () { return soloView; },
    setFocusFloor: setFocusFloor, focusFloor: function () { return focusFloor; },
    toggleShowAllFloors: toggleShowAllFloors,
    showAllFloors: function () { return showAllFloors; },
    POSITIONS: POSITIONS, personIn: personIn, positionLabel: positionLabel, noAccess: noAccess,
    // shared with owner.js
    ui: { esc: esc, iconSvg: iconSvg, folderTabs: folderTabs, nextRow: nextRow, renderNext: renderNext,
          itemLabel: itemLabel, dayCount: dayCount, stepName: stepName, stepCards: stepCards, punchlistLine: punchlistLine }
  };
})();
