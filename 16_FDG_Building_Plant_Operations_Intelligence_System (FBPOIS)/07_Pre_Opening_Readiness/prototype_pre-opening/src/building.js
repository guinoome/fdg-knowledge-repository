// Draw the building as an SVG. One drawing, parameterized by:
// - chosen step (which floors count, which dim)
// - focusFloors (highlight)
// - markedRooms ({ roomId: 'dot'|'red' }) for lime/red dots overlayed on windows
// - compact: boolean (Technician's ringed-room, or Plant's four cells)
//
// Floors run 10 at top down to 3 at the bottom. 12 rooms per floor.
// Below the floors: public areas as bays. Below ground: Power/Water/Fire cells.
// Roof: Cooling. Left: Lift shaft. Right outside: Permits/Team/Handover slips.

window.BUILDING = (function () {
  // Colors (dark theme first)
  const C = {
    night:    '#17090C',
    dusk:     '#17090C',
    paper:    '#F8F4F2',
    ink:      '#201215',
    lime:     '#C81E2E',
    lit:      '#FFE9BF',
    dark:     '#5A3036',
    good:     '#3FB667',
    ontime:   '#D6DFE3',
    late:     '#E8A33D',
    block:    '#F0565A',
    nodata:   '#8B97A0',
    mute:     '#8B97A0',
    dimFloor: '#2b3a40'
  };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function gateColor(state) {
    if (state === 'Done')     return C.good;
    if (state === 'On time')  return C.ontime;
    if (state === 'Late')     return C.late;
    if (state === 'Blocker')  return C.block;
    if (state === 'No data' || state === 'Dash') return C.nodata;
    return C.nodata;
  }

  // Build an SVG for the Chief / Area / Duty / Supervisor views.
  function fullBuilding(opts) {
    opts = opts || {};
    const step = opts.step || window.DB.step();
    const countedFloors = step.floors === 'all' ? window.PROPERTY.floors : step.floors;
    const highlightSet = new Set(opts.focusFloors || countedFloors);

    // Dimensions — scales to container. Taller now to fit 15 guest floors,
    // the roof-deck plant row above the Cooling strip, and the podium rows
    // (L4, L3, GF added 2026-12-24) below the guest floors.
    const podiumList = window.PROPERTY.podium || [];
    const podiumRowH = 34;
    const podiumBlockH = podiumList.length * podiumRowH;
    const W = 400, H = 740 + podiumBlockH + 8;
    const roofDeckH = 50;             // plant items + "+" tile
    const roofStripH = 20;            // Cooling strip under the roof deck
    const roofTop = 6;
    const roofStripY = roofTop + roofDeckH + 2;
    const floorsTop = roofStripY + roofStripH + 6;
    const floorH = 22;                // 15 floors * 22 = 330
    const floorsBottom = floorsTop + floorH * window.PROPERTY.floors.length;
    const podiumTop = floorsBottom + 6;
    const podiumBottom = podiumTop + podiumBlockH;
    const areaH = 44;
    const areasTop = podiumBottom + 8;
    const groundY = areasTop + areaH + 10;
    const basementH = 90;
    const left = 48, buildingW = 280;

    // Widest floor sets the window grid so columns line up.
    const maxRooms = window.PROPERTY.floors.reduce(function (m, f) {
      var rpf = window.PROPERTY.roomsPerFloor(f);
      return rpf > m ? rpf : m;
    }, 1);

    // Gate states (for colors)
    const gs = {};
    window.GATES.forEach(function (g) { gs[g.id] = window.GATES_LOGIC.gateState(g.id, step); });

    const parts = [];
    // Sky background
    parts.push('<rect x="0" y="0" width="' + W + '" height="' + groundY + '" fill="' + C.night + '"/>');
    parts.push('<rect x="0" y="' + groundY + '" width="' + W + '" height="' + (H - groundY) + '" fill="' + C.dusk + '"/>');
    // Ground line
    parts.push('<line x1="0" y1="' + groundY + '" x2="' + W + '" y2="' + groundY + '" stroke="#102028" stroke-width="2"/>');

    // Roof deck plant row (2026-12-24). Draws seeded plant items as chips
    // plus a "+" tile keyed with data-add-plant for app.js to pick up.
    const roofItems = (window.DB.of('plant-item') || []).filter(function (p) { return p.location === 'roof-deck'; });
    parts.push('<rect x="' + left + '" y="' + roofTop + '" width="' + buildingW + '" height="' + roofDeckH + '" fill="#241014" stroke="#5A3036"/>');
    parts.push('<text x="' + (left + 6) + '" y="' + (roofTop + 12) + '" fill="' + C.mute + '" font-size="9">Roof deck</text>');
    const chipPad = 6, chipH = 26;
    const chipCount = roofItems.length + 1; // +1 for the "+" tile
    const chipW = (buildingW - chipPad * 2) / Math.max(chipCount, 4);
    roofItems.forEach(function (it, i) {
      const cx = left + chipPad + i * chipW;
      const cy = roofTop + roofDeckH - chipH - 4;
      parts.push('<g data-plant="' + esc(it.id) + '" style="cursor:pointer">');
      parts.push('<rect x="' + cx.toFixed(1) + '" y="' + cy + '" width="' + (chipW - 2).toFixed(1) + '" height="' + chipH + '" rx="5" fill="#241014" stroke="' + C.lime + '"/>');
      parts.push('<text x="' + (cx + chipW / 2).toFixed(1) + '" y="' + (cy + chipH / 2 + 4) + '" fill="' + C.paper + '" font-size="9" text-anchor="middle">' + esc(it.short || it.name) + '</text>');
      parts.push('</g>');
    });
    // The "+" tile — tap to add a new roof-deck plant item.
    const addX = left + chipPad + roofItems.length * chipW;
    const addY = roofTop + roofDeckH - chipH - 4;
    parts.push('<g data-add-plant="roof-deck" style="cursor:pointer" tabindex="0" role="button" aria-label="Add a roof-deck plant item">');
    parts.push('<rect x="' + addX.toFixed(1) + '" y="' + addY + '" width="' + (chipW - 2).toFixed(1) + '" height="' + chipH + '" rx="5" fill="transparent" stroke="' + C.lime + '" stroke-dasharray="3,2"/>');
    parts.push('<text x="' + (addX + chipW / 2).toFixed(1) + '" y="' + (addY + chipH / 2 + 5) + '" fill="' + C.lime + '" font-size="14" text-anchor="middle">+</text>');
    parts.push('</g>');

    // Roof strip: Cooling
    const coolColor = gateColor(gs.cooling.state);
    parts.push('<g data-gate="cooling" style="cursor:pointer" tabindex="0" role="button" aria-label="Cooling, ' + gs.cooling.state + ', ' + gs.cooling.x + ' of ' + gs.cooling.y + '">');
    parts.push('<rect x="' + left + '" y="' + roofStripY + '" width="' + buildingW + '" height="' + roofStripH + '" fill="#241014" stroke="' + coolColor + '" stroke-width="2"/>');
    parts.push('<circle cx="' + (left + 10) + '" cy="' + (roofStripY + roofStripH / 2) + '" r="4" fill="' + coolColor + '"/>');
    parts.push('<text x="' + (left + 22) + '" y="' + (roofStripY + roofStripH / 2 + 4) + '" fill="' + C.paper + '" font-size="10">Cooling ' + gs.cooling.x + '/' + gs.cooling.y + '</text>');
    parts.push('</g>');

    // Lift shaft drawn FIRST (before the guest and podium floor labels)
    // so the floor-number text paints on top of the shaft's dark fill and
    // stays readable.
    const liftColor = gateColor(gs.lifts.state);
    parts.push('<g data-gate="lifts" style="cursor:pointer" tabindex="0" role="button" aria-label="Lifts, ' + gs.lifts.state + ', ' + gs.lifts.x + ' of ' + gs.lifts.y + '">');
    parts.push('<rect x="' + (left - 32) + '" y="' + floorsTop + '" width="18" height="' + (podiumBottom - floorsTop) + '" fill="#241014" stroke="' + liftColor + '" stroke-width="2"/>');
    parts.push('<circle cx="' + (left - 23) + '" cy="' + (podiumBottom + 10) + '" r="5" fill="' + liftColor + '"/>');
    parts.push('<text x="' + (left - 23) + '" y="' + (podiumBottom + 28) + '" fill="' + C.paper + '" font-size="9" text-anchor="middle">Lifts ' + gs.lifts.x + '/' + gs.lifts.y + '</text>');
    parts.push('</g>');

    // Guest floors — one row per floor, 19 at the top, 5 at the bottom.
    // Columns line up on the maxRooms grid; a short floor (19's 7 rooms) is
    // centred so it reads like a penthouse strip rather than a half-row.
    const sortedFloors = window.PROPERTY.floors.slice().sort(function (a, b) { return b - a; });
    sortedFloors.forEach(function (floor, i) {
      const y = floorsTop + i * floorH;
      const isCounted = (step.floors === 'all') || countedFloors.indexOf(floor) >= 0;
      const dim = !isCounted;
      const rpf = window.PROPERTY.roomsPerFloor(floor);

      const floorColor = isCounted ? C.paper : C.nodata;
      if (highlightSet.has(floor) && !dim) {
        parts.push('<rect x="' + (left - 10) + '" y="' + (y + 4) + '" width="4" height="' + (floorH - 8) + '" fill="' + C.paper + '"/>');
      }
      parts.push('<text x="' + (left - 18) + '" y="' + (y + floorH - 7) + '" fill="' + floorColor + '" font-size="10" text-anchor="end">' + floor + '</text>');

      const winW = (buildingW - 12) / maxRooms;
      const winH = floorH - 6;
      const floorLeftPad = 6 + (maxRooms - rpf) * winW / 2;  // centre short floors
      for (var r = 1; r <= rpf; r++) {
        const rid = 'room-' + (floor * 100 + r);
        const room = window.DB.byId(rid);
        var fill = C.dark;
        if (room && window.GATES_LOGIC.hasOpenCriticalSnagInRoom(room)) fill = C.block;
        else if (room && room.state === 'Released') fill = C.lit;
        else if (dim) fill = '#141d21';
        const wx = left + floorLeftPad + (r - 1) * winW;
        parts.push('<rect x="' + wx.toFixed(1) + '" y="' + (y + 3) + '" width="' + (winW - 1).toFixed(1) + '" height="' + winH + '" fill="' + fill + '" stroke="#17090C" />');
        if (opts.marked && opts.marked[rid] === 'dot') {
          parts.push('<circle cx="' + (wx + winW / 2).toFixed(1) + '" cy="' + (y + floorH / 2) + '" r="2.5" fill="' + C.lime + '"/>');
        }
      }
    });

    // Podium levels (GF, L3, L4 — order top-to-bottom as PROPERTY.podium).
    // Each row shows its label on the left, any assigned plant-items as
    // chips, and a dashed "+" tile that prompts for a new item. Keeping
    // podium rows the same horizontal extent as the guest floors makes
    // the building read as one block.
    const podiumChipPad = 6, podiumChipH = 22;
    podiumList.forEach(function (lvl, idx) {
      const py = podiumTop + idx * podiumRowH;
      const items = (window.DB.of('plant-item') || []).filter(function (p) { return p.location === lvl.id; });
      // Row background
      parts.push('<rect x="' + left + '" y="' + py + '" width="' + buildingW + '" height="' + (podiumRowH - 2) + '" fill="#241014" stroke="#5A3036"/>');
      // Level label on the left (mirrors the floor numbers above)
      parts.push('<text x="' + (left - 18) + '" y="' + (py + podiumRowH / 2 + 3) + '" fill="' + C.paper + '" font-size="10" text-anchor="end">' + esc(lvl.label) + '</text>');
      // Chip strip inside the row
      const chipZoneX = left + podiumChipPad;
      const chipZoneW = buildingW - podiumChipPad * 2;
      const slots = items.length + 1;
      const slotW = chipZoneW / Math.max(slots, 4);
      items.forEach(function (it, i) {
        const cx = chipZoneX + i * slotW;
        const cy = py + (podiumRowH - podiumChipH) / 2;
        parts.push('<g data-plant="' + esc(it.id) + '" style="cursor:pointer">');
        parts.push('<rect x="' + cx.toFixed(1) + '" y="' + cy.toFixed(1) + '" width="' + (slotW - 2).toFixed(1) + '" height="' + podiumChipH + '" rx="4" fill="#241014" stroke="' + C.lime + '"/>');
        parts.push('<text x="' + (cx + slotW / 2).toFixed(1) + '" y="' + (cy + podiumChipH / 2 + 3) + '" fill="' + C.paper + '" font-size="9" text-anchor="middle">' + esc(it.short || it.name) + '</text>');
        parts.push('</g>');
      });
      // "+" tile for this podium level
      const addCx = chipZoneX + items.length * slotW;
      const addCy = py + (podiumRowH - podiumChipH) / 2;
      parts.push('<g data-add-plant="' + esc(lvl.id) + '" style="cursor:pointer" tabindex="0" role="button" aria-label="Add an item to ' + esc(lvl.label) + '">');
      parts.push('<rect x="' + addCx.toFixed(1) + '" y="' + addCy.toFixed(1) + '" width="' + (slotW - 2).toFixed(1) + '" height="' + podiumChipH + '" rx="4" fill="transparent" stroke="' + C.lime + '" stroke-dasharray="3,2"/>');
      parts.push('<text x="' + (addCx + slotW / 2).toFixed(1) + '" y="' + (addCy + podiumChipH / 2 + 4) + '" fill="' + C.lime + '" font-size="12" text-anchor="middle">+</text>');
      parts.push('</g>');
    });

    // Public areas band (across the lower face)
    parts.push('<rect x="' + left + '" y="' + areasTop + '" width="' + buildingW + '" height="' + areaH + '" fill="#241014" stroke="#17090C"/>');
    const areas = window.DB.of('area');
    const abw = buildingW / Math.max(areas.length, 1);
    areas.forEach(function (a, i) {
      var fill = (a.state === 'Released') ? C.lit : C.dark;
      if (window.GATES_LOGIC.hasOpenCriticalSnagInArea(a)) fill = C.block;
      const ax = left + i * abw + 4;
      parts.push('<rect x="' + ax.toFixed(1) + '" y="' + (areasTop + 6) + '" width="' + (abw - 8).toFixed(1) + '" height="' + (areaH - 14) + '" fill="' + fill + '" stroke="#17090C" aria-label="' + a.name + ' ' + a.state + '"><title>' + a.name + '</title></rect>');
    });

    // Lift shaft was drawn earlier (above the floor rows) so the floor
    // labels paint on top of it. Its "Lifts N/N" caption sits just below
    // the podium rows — handled there.

    // Basement: 3 cells (Power, Water, Fire)
    const cellIds = ['power', 'water', 'fire'];
    const cellW = buildingW / 3;
    cellIds.forEach(function (gid, i) {
      const g = gs[gid];
      const color = gateColor(g.state);
      const bx = left + i * cellW + 2;
      const by = groundY + 8;
      parts.push('<g data-gate="' + gid + '" style="cursor:pointer" tabindex="0" role="button" aria-label="' + gid + ', ' + g.state + ', ' + g.x + ' of ' + g.y + '">');
      parts.push('<rect x="' + bx.toFixed(1) + '" y="' + by + '" width="' + (cellW - 4).toFixed(1) + '" height="' + basementH + '" fill="#241014" stroke="' + color + '" stroke-width="2"/>');
      parts.push('<circle cx="' + (bx + 10) + '" cy="' + (by + 14) + '" r="5" fill="' + color + '"/>');
      parts.push('<text x="' + (bx + 20) + '" y="' + (by + 18) + '" fill="' + C.paper + '" font-size="11">' + gid[0].toUpperCase() + gid.slice(1) + '</text>');
      parts.push('<text x="' + (bx + 10) + '" y="' + (by + basementH - 10) + '" fill="' + C.paper + '" font-size="11">' + g.x + ' of ' + g.y + '</text>');
      parts.push('</g>');
    });

    // Right-side slips: Permits, Team, Handover
    const slipX = left + buildingW + 14;
    const slipIds = ['permits', 'team', 'handover'];
    slipIds.forEach(function (gid, i) {
      const g = gs[gid];
      const color = gateColor(g.state);
      const sy = floorsTop + i * 72;
      parts.push('<g data-gate="' + gid + '" style="cursor:pointer" tabindex="0" role="button" aria-label="' + gid + ', ' + g.state + ', ' + g.x + ' of ' + g.y + '">');
      parts.push('<rect x="' + slipX + '" y="' + sy + '" width="56" height="60" fill="' + C.paper + '" stroke="' + color + '" stroke-width="2"/>');
      parts.push('<circle cx="' + (slipX + 10) + '" cy="' + (sy + 10) + '" r="4" fill="' + color + '"/>');
      parts.push('<text x="' + (slipX + 6) + '" y="' + (sy + 28) + '" fill="' + C.ink + '" font-size="10">' + g.x + '/' + g.y + '</text>');
      parts.push('<text x="' + (slipX + 6) + '" y="' + (sy + 50) + '" fill="' + C.ink + '" font-size="10">' + gid[0].toUpperCase() + gid.slice(1) + '</text>');
      parts.push('</g>');
    });

    return '<svg class="bldg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Hotel progress picture">' + parts.join('') + '</svg>';
  }

  // Plant Supervisor's compact "four cells"
  function fourCells(step) {
    const ids = ['cooling', 'power', 'water', 'fire'];
    step = step || window.DB.step();
    const W = 400, H = 220, cellW = (W - 20) / 2, cellH = (H - 20) / 2;
    const parts = ['<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="' + C.night + '"/>'];
    ids.forEach(function (id, i) {
      const g = window.GATES_LOGIC.gateState(id, step);
      const col = gateColor(g.state);
      const x = 10 + (i % 2) * cellW;
      const y = 10 + Math.floor(i / 2) * cellH;
      parts.push('<g data-gate="' + id + '" style="cursor:pointer">');
      parts.push('<rect x="' + x + '" y="' + y + '" width="' + (cellW - 10) + '" height="' + (cellH - 10) + '" fill="#241014" stroke="' + col + '" stroke-width="2"/>');
      parts.push('<circle cx="' + (x + 18) + '" cy="' + (y + 20) + '" r="6" fill="' + col + '"/>');
      parts.push('<text x="' + (x + 32) + '" y="' + (y + 25) + '" fill="' + C.paper + '" font-size="14">' + id[0].toUpperCase() + id.slice(1) + '</text>');
      parts.push('<text x="' + (x + 18) + '" y="' + (y + cellH - 24) + '" fill="' + C.paper + '" font-size="18">' + g.x + ' of ' + g.y + '</text>');
      parts.push('<text x="' + (x + 18) + '" y="' + (y + cellH - 12) + '" fill="' + C.paper + '" font-size="11">' + g.state + '</text>');
      parts.push('</g>');
    });
    return '<svg class="plant" viewBox="0 0 ' + W + ' ' + H + '">' + parts.join('') + '</svg>';
  }

  // Three paper slips only (Admin Assistant)
  function threeSlips(step) {
    step = step || window.DB.step();
    const ids = ['permits', 'team', 'handover'];
    const W = 400, H = 220;
    const parts = ['<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="' + C.dusk + '"/>'];
    ids.forEach(function (id, i) {
      const g = window.GATES_LOGIC.gateState(id, step);
      const col = gateColor(g.state);
      const x = 20 + i * 120, y = 30;
      parts.push('<g data-gate="' + id + '" style="cursor:pointer">');
      parts.push('<rect x="' + x + '" y="' + y + '" width="100" height="160" fill="' + C.paper + '" stroke="' + col + '" stroke-width="2"/>');
      parts.push('<circle cx="' + (x + 14) + '" cy="' + (y + 16) + '" r="5" fill="' + col + '"/>');
      parts.push('<text x="' + (x + 10) + '" y="' + (y + 50) + '" fill="' + C.ink + '" font-size="22">' + g.x + '/' + g.y + '</text>');
      parts.push('<text x="' + (x + 10) + '" y="' + (y + 80) + '" fill="' + C.ink + '" font-size="14">' + id[0].toUpperCase() + id.slice(1) + '</text>');
      parts.push('<text x="' + (x + 10) + '" y="' + (y + 100) + '" fill="' + C.ink + '" font-size="11">' + g.state + '</text>');
      parts.push('</g>');
    });
    return '<svg class="slips" viewBox="0 0 ' + W + ' ' + H + '">' + parts.join('') + '</svg>';
  }

  // Technician's single room ringed. Room numbers come in as 3-digit for
  // floors 5-9 (e.g. room-507) and 4-digit for 10+ (room-1012, room-1907),
  // so we split on the last two digits and treat the rest as the floor.
  function singleRoom(roomId) {
    const m = /^room-(\d+?)(\d{2})$/.exec(roomId);
    const floor = m ? parseInt(m[1], 10) : 0;
    const roomNum = m ? parseInt(m[2], 10) : 0;
    const W = 400, H = 340;
    const parts = ['<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="' + C.night + '"/>'];
    const sortedFloors = window.PROPERTY.floors.slice().sort(function (a, b) { return b - a; });
    const floorH = 18, left = 40, buildingW = 320, topY = 16;
    const maxRooms = window.PROPERTY.floors.reduce(function (m, f) {
      var rpf = window.PROPERTY.roomsPerFloor(f);
      return rpf > m ? rpf : m;
    }, 1);
    sortedFloors.forEach(function (fl, i) {
      const y = topY + i * floorH;
      parts.push('<text x="' + (left - 10) + '" y="' + (y + floorH - 6) + '" fill="#4b5a60" font-size="9" text-anchor="end">' + fl + '</text>');
      const rpf = window.PROPERTY.roomsPerFloor(fl);
      const winW = (buildingW - 10) / maxRooms;
      const floorLeftPad = (maxRooms - rpf) * winW / 2;
      for (var r = 1; r <= rpf; r++) {
        const wx = left + floorLeftPad + (r - 1) * winW;
        const isTarget = (fl === floor && r === roomNum);
        parts.push('<rect x="' + wx.toFixed(1) + '" y="' + (y + 3) + '" width="' + (winW - 1).toFixed(1) + '" height="' + (floorH - 7) + '" fill="' + (isTarget ? C.lit : '#141d21') + '"/>');
        if (isTarget) {
          parts.push('<rect x="' + (wx - 2).toFixed(1) + '" y="' + (y + 1) + '" width="' + (winW + 2).toFixed(1) + '" height="' + (floorH - 3) + '" fill="none" stroke="' + C.lime + '" stroke-width="2"/>');
        }
      }
    });
    return '<svg class="bldg bldg-single" viewBox="0 0 ' + W + ' ' + H + '">' + parts.join('') + '</svg>';
  }

  // Slice 6 — per-floor room grid. Variable width: 25 rooms for 5-18, 7
  // for 19 (penthouse). Chief or Area Manager uses this to see which
  // rooms on a given floor are released, in repair, or holding a
  // critical snag. Room numbers shrink once the row gets busy so the
  // 25-wide floors still read.
  function floorGrid(floor) {
    const rpf = window.PROPERTY.roomsPerFloor(floor);
    const rooms = window.DB.of('room').filter(function (r) { return r.floor === floor; });
    const W = 400, rowH = 84, pad = 10;
    const winW = (W - pad * 2) / rpf;
    const fontSize = rpf > 15 ? 8 : 11;
    const parts = ['<rect x="0" y="0" width="' + W + '" height="' + rowH + '" fill="' + C.night + '"/>'];
    for (var i = 0; i < rpf; i++) {
      const room = rooms.find(function (r) { return r.number % 100 === (i + 1); });
      if (!room) continue;
      var fill = C.dark;
      if (window.GATES_LOGIC.hasOpenCriticalSnagInRoom(room)) fill = C.block;
      else if (room.state === 'Released') fill = C.lit;
      else if (room.state === 'Ready for Inspection') fill = '#2b4a4f';
      else if (room.state === 'Repair In Progress') fill = '#3a2c10';
      const wx = pad + i * winW;
      const fg = fill === C.lit ? C.ink : C.paper;
      // On 25-wide floors show only the last two digits (the room number
      // within the floor); the floor is already in the section heading.
      const label = rpf > 15
        ? ('0' + (room.number % 100)).slice(-2)
        : String(room.number);
      parts.push('<rect x="' + wx.toFixed(1) + '" y="' + 14 + '" width="' + (winW - 2).toFixed(1) + '" height="' + (rowH - 28) + '" fill="' + fill + '" stroke="#17090C"/>');
      parts.push('<text x="' + (wx + winW / 2).toFixed(1) + '" y="' + (rowH / 2 + 5) + '" fill="' + fg + '" font-size="' + fontSize + '" text-anchor="middle">' + label + '</text>');
    }
    return '<svg class="floor-grid" viewBox="0 0 ' + W + ' ' + rowH + '" role="img" aria-label="Floor ' + floor + ' rooms">' + parts.join('') + '</svg>';
  }

  // Punchlist state for one room. Rooms with an open critical snag are
  // Safety (a stop sign); released rooms are Clear; rooms a floor above
  // the current construction stage are Not built. The rest fall into
  // Inspect / Open / Verify by the room's own state.
  function punchStateForRoom(floor, roomId) {
    var stage = window.PROPERTY.stageOf(floor);
    if (stage < 0) return 'not-built';
    var room = window.DB.byId(roomId);
    if (room && window.GATES_LOGIC.hasOpenCriticalSnagInRoom(room)) return 'safety';
    if (!room) return 'not-built';
    if (room.state === 'Released') return 'clear';
    if (room.state === 'Ready for Inspection') return 'verify';
    if (room.state === 'Repair In Progress') return 'open';
    // Punchlist records are a stronger signal than the base room state:
    // a Complete punchlist shows as Verify (the room is ready for the
    // final check); an In-progress punchlist shows as Open (inspection
    // is actively on) (stage 6, 2026-12-27).
    var pls = window.DB.of('punchlist').filter(function (p) { return p.roomId === roomId; });
    if (pls.some(function (p) { return p.state === 'Complete'; })) return 'verify';
    if (pls.some(function (p) { return p.state === 'In progress'; })) return 'open';
    return 'inspect';
  }
  function punchColor(id) {
    var s = window.PUNCH_STATES.find(function (x) { return x.id === id; });
    return s ? s.color : C.nodata;
  }
  function stageColor(floor) {
    var stage = window.PROPERTY.stageOf(floor);
    if (stage < 0) return window.NOT_BUILT.color;
    var s = window.STAGES[stage];
    return s ? s.color : window.NOT_BUILT.color;
  }
  function ink(hex) {
    // Dark text when the fill is light; paper text otherwise.
    var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hex || '');
    if (!m) return C.paper;
    var y = parseInt(m[1], 16) * 0.299 + parseInt(m[2], 16) * 0.587 + parseInt(m[3], 16) * 0.114;
    return y > 170 ? C.ink : C.paper;
  }

  // Solo home drawing. No Cooling strip, no Lifts shaft, no basement,
  // no right-side slips — all live in the nine-cell grid below. Two
  // views: progress (per-floor stage colour) and punchlist (per-room
  // state). Public areas and the roof deck stay in both.
  function soloBuilding(opts) {
    opts = opts || {};
    const view = opts.view === 'punchlist' ? 'punchlist' : 'progress';
    const step = opts.step || window.DB.step();
    const countedFloors = step.floors === 'all' ? window.PROPERTY.floors : step.floors;

    const podiumList = window.PROPERTY.podium || [];
    const podiumRowH = 30;
    const podiumBlockH = podiumList.length * podiumRowH;
    const roofDeckH = 50;
    const roofTop = 6;
    const floorsTop = roofTop + roofDeckH + 8;
    const floorH = 20;
    const nFloors = window.PROPERTY.floors.length;
    const floorsBottom = floorsTop + floorH * nFloors;
    const podiumTop = floorsBottom + 6;
    const podiumBottom = podiumTop + podiumBlockH;
    const areaH = 40;
    const areasTop = podiumBottom + 6;
    const H = areasTop + areaH + 8;
    const left = 40, buildingW = 260, rightCol = 44;
    const W = left + buildingW + rightCol + 8;

    const parts = [];
    parts.push('<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="' + C.night + '"/>');

    // Roof deck plant row (same as full building).
    const roofItems = (window.DB.of('plant-item') || []).filter(function (p) { return p.location === 'roof-deck'; });
    parts.push('<rect x="' + left + '" y="' + roofTop + '" width="' + buildingW + '" height="' + roofDeckH + '" fill="#241014" stroke="#5A3036"/>');
    parts.push('<text x="' + (left + 6) + '" y="' + (roofTop + 12) + '" fill="' + C.mute + '" font-size="9">Roof deck</text>');
    const chipPad = 6, chipH = 26;
    const chipCount = roofItems.length + 1;
    const chipW = (buildingW - chipPad * 2) / Math.max(chipCount, 4);
    roofItems.forEach(function (it, i) {
      const cx = left + chipPad + i * chipW;
      const cy = roofTop + roofDeckH - chipH - 4;
      parts.push('<g data-plant="' + esc(it.id) + '" style="cursor:pointer">');
      parts.push('<rect x="' + cx.toFixed(1) + '" y="' + cy + '" width="' + (chipW - 2).toFixed(1) + '" height="' + chipH + '" rx="5" fill="#241014" stroke="' + C.lime + '"/>');
      parts.push('<text x="' + (cx + chipW / 2).toFixed(1) + '" y="' + (cy + chipH / 2 + 4) + '" fill="' + C.paper + '" font-size="9" text-anchor="middle">' + esc(it.short || it.name) + '</text>');
      parts.push('</g>');
    });
    const addX = left + chipPad + roofItems.length * chipW;
    const addY = roofTop + roofDeckH - chipH - 4;
    parts.push('<g data-add-plant="roof-deck" style="cursor:pointer" tabindex="0" role="button" aria-label="Add a roof-deck plant item">');
    parts.push('<rect x="' + addX.toFixed(1) + '" y="' + addY + '" width="' + (chipW - 2).toFixed(1) + '" height="' + chipH + '" rx="5" fill="transparent" stroke="' + C.lime + '" stroke-dasharray="3,2"/>');
    parts.push('<text x="' + (addX + chipW / 2).toFixed(1) + '" y="' + (addY + chipH / 2 + 5) + '" fill="' + C.lime + '" font-size="14" text-anchor="middle">+</text>');
    parts.push('</g>');

    // Floor rows with the widest floor setting the window grid.
    const maxRooms = window.PROPERTY.floors.reduce(function (m, f) {
      var rpf = window.PROPERTY.roomsPerFloor(f);
      return rpf > m ? rpf : m;
    }, 1);
    const sortedFloors = window.PROPERTY.floors.slice().sort(function (a, b) { return b - a; });
    sortedFloors.forEach(function (floor, i) {
      const y = floorsTop + i * floorH;
      const isCounted = (step.floors === 'all') || countedFloors.indexOf(floor) >= 0;
      const rpf = window.PROPERTY.roomsPerFloor(floor);
      const floorStage = window.PROPERTY.stageOf(floor);
      const stageFill = stageColor(floor);

      // Floor number on the left, dimmer when not in the chosen step.
      // Tap the number to open the floors screen focused on this floor
      // (stage 5, 2026-12-27). The <g> carries a generous hit box so a
      // thumb can land on the one-digit label.
      parts.push('<g data-floor-goto="' + floor + '" style="cursor:pointer" tabindex="0" role="button" aria-label="Floor ' + floor + ' detail">');
      parts.push('<rect x="' + (left - 26) + '" y="' + (y + 2) + '" width="22" height="' + (floorH - 4) + '" fill="transparent"/>');
      parts.push('<text x="' + (left - 10) + '" y="' + (y + floorH - 6) + '" fill="' + (isCounted ? C.paper : C.nodata) + '" font-size="10" text-anchor="end">' + floor + '</text>');
      parts.push('</g>');

      // Progress view paints the row in its stage colour. Punchlist view
      // paints each room by its own state; the row background drops to
      // wine so the dots read.
      const rowBg = view === 'progress' ? stageFill : '#241014';
      parts.push('<rect x="' + left + '" y="' + (y + 2) + '" width="' + buildingW + '" height="' + (floorH - 4) + '" fill="' + rowBg + '" stroke="#17090C"/>');

      const winW = (buildingW - 10) / maxRooms;
      const winH = floorH - 8;
      const floorLeftPad = 5 + (maxRooms - rpf) * winW / 2;
      // Count for this floor. Under Progress: released rooms (the
      // Clean-ready count that goes next to the day countdown). Under
      // Punchlist: rooms whose punchlist is Clear.
      var done = 0;
      for (var r = 1; r <= rpf; r++) {
        const rid = 'room-' + (floor * 100 + r);
        var fill;
        var pstate = null;
        if (view === 'punchlist') {
          pstate = punchStateForRoom(floor, rid);
          fill = punchColor(pstate);
          if (pstate === 'clear') done++;
        } else {
          // Progress — every room on a built floor reads as the floor's
          // stage colour. The lit overlay for released rooms is gone;
          // the released count on the right carries that signal now
          // (stage 4, 2026-12-27). Not-built floors stay dark.
          fill = floorStage < 0 ? window.NOT_BUILT.color : stageFill;
          const room = window.DB.byId(rid);
          if (room && room.state === 'Released') done++;
        }
        const wx = left + floorLeftPad + (r - 1) * winW;
        // Punchlist rooms are tappable — tap routes to the room's place
        // card (which shows its punchlist and open snags). Progress
        // rooms stay read-only to keep the picture passive.
        if (view === 'punchlist') {
          parts.push('<g data-room="' + esc(rid) + '" data-pos="app-owner" data-folder="rooms" style="cursor:pointer" tabindex="0" role="button" aria-label="Room ' + (floor * 100 + r) + ', ' + pstate + '">');
        }
        parts.push('<rect x="' + wx.toFixed(1) + '" y="' + (y + 4) + '" width="' + (winW - 1).toFixed(1) + '" height="' + winH + '" fill="' + fill + '" stroke="#17090C"/>');
        if (view === 'punchlist' && pstate === 'safety') {
          parts.push('<rect x="' + (wx + 1).toFixed(1) + '" y="' + (y + 5) + '" width="' + (winW - 3).toFixed(1) + '" height="' + (winH - 2) + '" fill="none" stroke="#FFFFFF" stroke-width="1"/>');
        }
        if (view === 'punchlist') parts.push('</g>');
      }
      // Count on the right: "done / total" per floor.
      const tx = left + buildingW + 6;
      parts.push('<text x="' + tx + '" y="' + (y + floorH - 6) + '" fill="' + C.paper + '" font-size="10">' + done + '/' + rpf + '</text>');
    });

    // Podium levels (same as full building, minus any decoration).
    const podiumChipPad = 6, podiumChipH = 20;
    podiumList.forEach(function (lvl, idx) {
      const py = podiumTop + idx * podiumRowH;
      const items = (window.DB.of('plant-item') || []).filter(function (p) { return p.location === lvl.id; });
      parts.push('<rect x="' + left + '" y="' + py + '" width="' + buildingW + '" height="' + (podiumRowH - 2) + '" fill="#241014" stroke="#5A3036"/>');
      parts.push('<text x="' + (left - 10) + '" y="' + (py + podiumRowH / 2 + 3) + '" fill="' + C.paper + '" font-size="10" text-anchor="end">' + esc(lvl.label) + '</text>');
      const chipZoneX = left + podiumChipPad;
      const chipZoneW = buildingW - podiumChipPad * 2;
      const slots = items.length + 1;
      const slotW = chipZoneW / Math.max(slots, 4);
      items.forEach(function (it, i) {
        const cx = chipZoneX + i * slotW;
        const cy = py + (podiumRowH - podiumChipH) / 2;
        parts.push('<g data-plant="' + esc(it.id) + '" style="cursor:pointer">');
        parts.push('<rect x="' + cx.toFixed(1) + '" y="' + cy.toFixed(1) + '" width="' + (slotW - 2).toFixed(1) + '" height="' + podiumChipH + '" rx="4" fill="#241014" stroke="' + C.lime + '"/>');
        parts.push('<text x="' + (cx + slotW / 2).toFixed(1) + '" y="' + (cy + podiumChipH / 2 + 3) + '" fill="' + C.paper + '" font-size="9" text-anchor="middle">' + esc(it.short || it.name) + '</text>');
        parts.push('</g>');
      });
      const addCx = chipZoneX + items.length * slotW;
      const addCy = py + (podiumRowH - podiumChipH) / 2;
      parts.push('<g data-add-plant="' + esc(lvl.id) + '" style="cursor:pointer" tabindex="0" role="button" aria-label="Add an item to ' + esc(lvl.label) + '">');
      parts.push('<rect x="' + addCx.toFixed(1) + '" y="' + addCy.toFixed(1) + '" width="' + (slotW - 2).toFixed(1) + '" height="' + podiumChipH + '" rx="4" fill="transparent" stroke="' + C.lime + '" stroke-dasharray="3,2"/>');
      parts.push('<text x="' + (addCx + slotW / 2).toFixed(1) + '" y="' + (addCy + podiumChipH / 2 + 4) + '" fill="' + C.lime + '" font-size="12" text-anchor="middle">+</text>');
      parts.push('</g>');
    });

    // Public areas band. Progress shows the stage colour; punchlist
    // shows per-area state (Released = Clear, open critical snag =
    // Safety, otherwise Inspect).
    parts.push('<rect x="' + left + '" y="' + areasTop + '" width="' + buildingW + '" height="' + areaH + '" fill="#241014" stroke="#17090C"/>');
    const areas = window.DB.of('area');
    const abw = buildingW / Math.max(areas.length, 1);
    areas.forEach(function (a, i) {
      var fill;
      if (view === 'punchlist') {
        if (window.GATES_LOGIC.hasOpenCriticalSnagInArea(a)) fill = punchColor('safety');
        else if (a.state === 'Released') fill = punchColor('clear');
        else fill = punchColor('inspect');
      } else {
        fill = (a.state === 'Released') ? C.lit : C.dark;
      }
      const ax = left + i * abw + 4;
      if (view === 'punchlist') {
        parts.push('<g data-room="' + esc(a.id) + '" data-pos="app-owner" data-folder="rooms" style="cursor:pointer" tabindex="0" role="button" aria-label="' + esc(a.name) + '">');
      }
      parts.push('<rect x="' + ax.toFixed(1) + '" y="' + (areasTop + 6) + '" width="' + (abw - 8).toFixed(1) + '" height="' + (areaH - 14) + '" fill="' + fill + '" stroke="#17090C"><title>' + esc(a.name) + '</title></rect>');
      if (view === 'punchlist' && fill === punchColor('safety')) {
        parts.push('<rect x="' + (ax + 1).toFixed(1) + '" y="' + (areasTop + 7) + '" width="' + (abw - 10).toFixed(1) + '" height="' + (areaH - 16) + '" fill="none" stroke="#FFFFFF" stroke-width="1"/>');
      }
      if (view === 'punchlist') parts.push('</g>');
    });

    return '<svg class="bldg bldg-solo" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Hotel ' + view + ' picture">' + parts.join('') + '</svg>';
  }

  return { fullBuilding: fullBuilding, soloBuilding: soloBuilding, fourCells: fourCells, threeSlips: threeSlips, singleRoom: singleRoom, floorGrid: floorGrid, gateColor: gateColor, stageColor: stageColor, punchColor: punchColor, ink: ink };
})();
