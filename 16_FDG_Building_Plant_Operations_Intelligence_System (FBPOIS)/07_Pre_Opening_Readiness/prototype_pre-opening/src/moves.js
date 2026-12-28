// The moves table from 02 section 3, as data. Every button that exists in
// the system is here — no move is possible without an entry. Fields:
//   type     — record type.
//   button   — move label ("Ready", "Done", "Issued"…).
//   from     — array of record.state values this move is valid from (null = any / create).
//   to       — new record.state; a function receives the old record and returns one.
//   who      — array of position ids OR the string "assigned" (record.person === me).
//   needs    — array of { field, label, kind } collected from the user before the move.
//   notBy    — array of prior-move names whose actor is shut out ("Done" → done actor can't do this).
//
// Access rules live in ACCESS.can — that function reads this table and the record's history.
// The record screen reads this table to decide which buttons to show.

window.MOVES = [
  // -------- Snag -----------------------------------------------------------
  { type: 'snag', button: 'Report',    from: null,                                to: 'New',         who: ['*'], needs: [] },
  { type: 'snag', button: 'Assign',    from: ['New'],                             to: 'Assigned',    who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'person', label: 'Who takes it', kind: 'tech-of-dept' }, { field: 'due', label: 'Due in how many days', kind: 'days' }] },
  { type: 'snag', button: 'Reassign',  from: ['Assigned','In Progress','Waiting'], to: 'Assigned',   who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'person', label: 'Who takes it', kind: 'tech-of-dept' }] },
  { type: 'snag', button: 'Start',     from: ['Assigned'],                        to: 'In Progress', who: ['assigned'], needs: [] },
  { type: 'snag', button: 'Wait',      from: ['In Progress'],                     to: 'Waiting',     who: ['assigned'], needs: [{ field: 'reason', label: 'Why', kind: 'one-of', options: ['part','access','contractor','permit'] }] },
  { type: 'snag', button: 'Resume',    from: ['Waiting'],                         to: 'In Progress', who: ['assigned'], needs: [] },
  { type: 'snag', button: 'Done',      from: ['In Progress'],                     to: 'Completed',   who: ['assigned'], needs: [{ field: 'photoAfter', label: 'Photo after', kind: 'photo' }] },
  { type: 'snag', button: 'Check',     from: ['Completed'],                       to: 'Verified',    who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [], notBy: ['Done'] },
  { type: 'snag', button: 'Return',    from: ['Completed'],                       to: 'In Progress', who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'snag', button: 'Close',     from: ['Verified'],                        to: 'Closed',      who: ['duty-engineer','service-manager','area-manager'], needs: [], notBy: ['Done','Check'] },
  { type: 'snag', button: 'Not a snag',from: ['New'],                             to: 'Closed',      who: ['duty-engineer','service-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }], notBy: ['Report'] },

  // -------- Snag, for the owner working alone (2026-12-27) ------------------
  // The trade fixes, the owner verifies, so Fixed always names the trade.
  { type: 'snag', button: 'Fixed',      from: ['New','Assigned','In Progress','Waiting'], to: 'Completed', who: ['app-owner'], needs: [{ field: 'fixedBy', label: 'Which trade fixed it', kind: 'one-of', options: ['Mechanical','Electrical','Plumbing','Fire','Data and locks','Doors','Finishes','Civil','Lifts','Other'] }, { field: 'photoAfter', label: 'Photo after', kind: 'photo' }] },
  { type: 'snag', button: 'Verify',     from: ['Completed','Verified'], to: 'Closed',      who: ['app-owner'], needs: [] },
  { type: 'snag', button: 'Return',     from: ['Completed','Verified'], to: 'In Progress', who: ['app-owner'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'snag', button: 'Reopen',     from: ['Closed'],               to: 'In Progress', who: ['app-owner'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'snag', button: 'Not a snag', from: ['New'],                  to: 'Closed',      who: ['app-owner'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },

  // -------- Test -----------------------------------------------------------
  { type: 'test', button: 'Ready',   from: ['Planned'], to: 'Ready',    who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'tester', label: 'Who tests', kind: 'tech-of-dept' }] },
  { type: 'test', button: 'Passed',  from: ['Ready'],   to: 'Passed',   who: ['assigned','maintenance-supervisor','plant-supervisor'], needs: [{ field: 'reading', label: 'Reading', kind: 'text' }, { field: 'photoAfter', label: 'Photo', kind: 'photo' }] },
  { type: 'test', button: 'Failed',  from: ['Ready'],   to: 'Failed',   who: ['assigned','maintenance-supervisor','plant-supervisor'], needs: [{ field: 'reading', label: 'Reading', kind: 'text' }, { field: 'photoAfter', label: 'Photo', kind: 'photo' }, { field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'test', button: 'Accept',  from: ['Passed'],  to: 'Accepted', who: ['duty-engineer','service-manager'], needs: [], notBy: ['Passed'] },
  { type: 'test', button: 'Refuse',  from: ['Passed'],  to: 'Failed',   who: ['duty-engineer','service-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'test', button: 'Retest',  from: ['Failed'],  to: '__new',    who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'due', label: 'Due in how many days', kind: 'days' }] },

  // -------- Room -----------------------------------------------------------
  { type: 'room', button: 'Snags found', from: ['Inspection Required'],                   to: 'Repair In Progress', who: ['maintenance-supervisor','duty-engineer','service-manager'], needs: [] },
  { type: 'room', button: 'Ready',       from: ['Inspection Required','Repair In Progress'], to: 'Ready for Inspection', who: ['maintenance-supervisor'], needs: [], guard: 'noCriticalSnag' },
  { type: 'room', button: 'Release',     from: ['Ready for Inspection'],                  to: 'Released', who: ['duty-engineer','service-manager'], needs: [], notBy: ['Ready'], guard: 'noCriticalSnag' },
  { type: 'room', button: 'Return',      from: ['Ready for Inspection'],                  to: 'Repair In Progress', who: ['duty-engineer','service-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  // Reopen fires from the app when a critical snag hits a Released room — never a user button.

  // -------- Permit ---------------------------------------------------------
  { type: 'permit', button: 'Add',        from: null,           to: 'To confirm', who: ['admin-assistant','area-manager'], needs: [{ field: 'name', label: 'Permit name', kind: 'text' }, { field: 'office', label: 'Office', kind: 'text' }, { field: 'due', label: 'Due in how many days', kind: 'days' }] },
  { type: 'permit', button: 'Needed',     from: ['To confirm'], to: 'To apply',   who: ['service-manager','area-manager'], needs: [] },
  { type: 'permit', button: 'Not needed', from: ['To confirm'], to: 'Not needed', who: ['service-manager','area-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'permit', button: 'Applied',    from: ['To apply','Refused'], to: 'Applied',    who: ['admin-assistant'], needs: [] },
  { type: 'permit', button: 'Inspection', from: ['Applied'],            to: 'Inspection', who: ['admin-assistant'], needs: [] },
  { type: 'permit', button: 'Refused',    from: ['Applied','Inspection'], to: 'Refused',  who: ['admin-assistant'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'permit', button: 'Issued',     from: ['Applied','Inspection'], to: 'Issued',   who: ['admin-assistant'], needs: [{ field: 'number', label: 'Permit number', kind: 'text' }, { field: 'expiry', label: 'Expires in how many days', kind: 'days' }, { field: 'copy', label: 'Copy', kind: 'photo' }] },
  { type: 'permit', button: 'Check',      from: ['Issued'],  to: 'Checked',  who: ['service-manager','area-manager'], needs: [], notBy: ['Issued'] },
  { type: 'permit', button: 'Return',     from: ['Issued'],  to: 'Applied',  who: ['service-manager','area-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'permit', button: 'Renew',      from: ['Checked'], to: 'To apply', who: ['admin-assistant'], needs: [{ field: 'due', label: 'Due in how many days', kind: 'days' }] },

  // -------- Decision -------------------------------------------------------
  { type: 'decision', button: 'Ask',     from: null,        to: 'Waiting',  who: ['duty-engineer','service-manager','area-manager'], needs: [{ field: 'question', label: 'Question', kind: 'text' }, { field: 'reason', label: 'Why it matters', kind: 'text' }, { field: 'control', label: 'What holds until decided', kind: 'text' }, { field: 'due', label: 'Decide by in how many days', kind: 'days' }] },
  { type: 'decision', button: 'Approve', from: ['Waiting'], to: 'Approved', who: ['chief-engineer'], needs: [], notBy: ['Ask'] },
  { type: 'decision', button: 'Refuse',  from: ['Waiting'], to: 'Refused',  who: ['chief-engineer'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },

  // -------- File -----------------------------------------------------------
  { type: 'file', button: 'Add',      from: null,          to: 'Missing',  who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager','admin-assistant'], needs: [{ field: 'system', label: 'System', kind: 'system' }, { field: 'kind', label: 'What file', kind: 'text' }, { field: 'due', label: 'Due in how many days', kind: 'days' }] },
  { type: 'file', button: 'Received', from: ['Missing'],   to: 'Received', who: ['admin-assistant','maintenance-supervisor','plant-supervisor'], needs: [{ field: 'copy', label: 'The file', kind: 'photo' }] },
  { type: 'file', button: 'Check',    from: ['Received'],  to: 'Checked',  who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [], notBy: ['Received'] },
  { type: 'file', button: 'Return',   from: ['Received'],  to: 'Missing',  who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'file', button: 'File',     from: ['Checked'],   to: 'Filed',    who: ['admin-assistant'], needs: [] },

  // -------- Post -----------------------------------------------------------
  { type: 'post', button: 'Add',     from: null,            to: 'Open',    who: ['admin-assistant','area-manager'], needs: [{ field: 'name', label: 'Post title', kind: 'text' }, { field: 'team', label: 'Team', kind: 'one-of', options: ['maintenance','operations','admin'] }, { field: 'startDate', label: 'Needed in how many days', kind: 'days' }] },
  { type: 'post', button: 'Hired',   from: ['Open'],        to: 'Hired',   who: ['admin-assistant'], needs: [{ field: 'person', label: 'Name', kind: 'text' }] },
  { type: 'post', button: 'Trained', from: ['Hired'],       to: 'Trained', who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager'], needs: [] },
  { type: 'post', button: 'Vacant',  from: ['Hired','Trained'], to: 'Open', who: ['admin-assistant'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },

  // -------- Purchase -------------------------------------------------------
  { type: 'purchase', button: 'Ask',       from: null,            to: 'Requested', who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager','area-manager','admin-assistant'], needs: [{ field: 'item', label: 'What to buy', kind: 'text' }, { field: 'quantity', label: 'How many', kind: 'text' }, { field: 'cost', label: 'Cost (one unit)', kind: 'text' }, { field: 'due', label: 'Needed in how many days', kind: 'days' }] },
  { type: 'purchase', button: 'Approve',   from: ['Requested'],   to: 'Approved',  who: ['area-manager','chief-engineer'], needs: [], notBy: ['Ask'], guard: 'withinLimitOrChief' },
  { type: 'purchase', button: 'Return',    from: ['Requested'],   to: 'Returned',  who: ['area-manager','chief-engineer'], needs: [{ field: 'reason', label: 'Why', kind: 'text' }] },
  { type: 'purchase', button: 'Ask again', from: ['Returned'],    to: 'Requested', who: ['maintenance-supervisor','plant-supervisor','duty-engineer','service-manager','area-manager','admin-assistant'], needs: [] },
  { type: 'purchase', button: 'Order',     from: ['Approved'],    to: 'Ordered',   who: ['admin-assistant'], needs: [{ field: 'supplier', label: 'Supplier', kind: 'text' }] },
  { type: 'purchase', button: 'Delivered', from: ['Ordered'],     to: 'Delivered', who: ['admin-assistant'], needs: [] },

  // -------- Memo (slice 5 addition, not in 02 section 3 table) -------------
  // A one-line team announcement visible to everyone. No approval chain.
  { type: 'memo', button: 'Post',   from: null,       to: 'Posted',   who: ['admin-assistant','duty-engineer','service-manager','area-manager','chief-engineer'], needs: [{ field: 'title', label: 'Title', kind: 'text' }, { field: 'body', label: 'What to say', kind: 'text' }] },
  { type: 'memo', button: 'Retire', from: ['Posted'], to: 'Retired',  who: ['admin-assistant','duty-engineer','service-manager'], needs: [] }
];

window.MOVES_BY_TYPE = window.MOVES.reduce(function (map, m) {
  (map[m.type] = map[m.type] || []).push(m);
  return map;
}, {});

// Items that support Can wait (02 section 5). A toggle, not a move — no history line.
window.CAN_WAIT_TYPES = ['test', 'room', 'area', 'post', 'file', 'purchase'];
