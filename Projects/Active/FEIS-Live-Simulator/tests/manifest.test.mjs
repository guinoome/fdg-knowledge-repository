// The checker that FPJIS-CORE-3510 describes, for this project: no requirement without proof, no proof without a test,
// no test without a requirement, and nothing called passed without evidence.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const at = path => new URL(`../${path}`, import.meta.url), read = path => fs.readFileSync(at(path), 'utf8');

// The small part of YAML this file uses: sections, records that start with "- id:", keys with one value, and lists of values.
function parse(text) {
  const out = {}; let section, record, key;
  const value = raw => (raw === '' ? [] : raw === '[]' ? [] : raw === 'null' ? null : raw.startsWith('"') ? JSON.parse(raw) : raw);
  text.split('\n').forEach((line, i) => {
    if (!line.trim() || line.trim().startsWith('#')) return;
    const where = `line ${i + 1}: ${line}`; let m;
    if ((m = /^(\w+):$/.exec(line))) { section = m[1]; out[section] = section === 'project' ? (record = {}) : []; return; }
    if ((m = /^ {2}- (id): (\S+)$/.exec(line))) { record = { id: m[2] }; out[section].push(record); return; }
    if ((m = /^ {2,4}(\w+):(?: (.*))?$/.exec(line))) { [, key] = m; assert.ok(!(key in record), `twice, ${where}`); record[key] = value(m[2] ?? ''); return; }
    if ((m = /^ {6}- (.+)$/.exec(line))) { assert.ok(Array.isArray(record[key]), where); record[key].push(value(m[1])); return; }
    assert.fail(`cannot read ${where}`);
  });
  return out;
}

const M = parse(read('fpjis-manifest.yaml')), byId = list => new Map(list.map(x => [x.id, x]));
const titles = file => [...read(file).matchAll(/^(?:for \([^\n]*\) )?test\((?:'((?:[^'\\]|\\.)*)'|`([^`]*)`)/gm)].map(m => (m[1] ?? m[2]).replace(/\\(.)/g, '$1').replace(/: \$\{system\}$/, ''));
const TESTS = Object.fromEntries(fs.readdirSync(at('tests')).filter(n => n.endsWith('.test.mjs') || n === 'browser.mjs').map(n => [`tests/${n}`, titles(`tests/${n}`)]));

test('every id is used once, and every link leads somewhere', () => {
  for (const s of ['modules', 'requirements', 'acceptance_criteria', 'work_packages', 'releases']) assert.equal(byId(M[s]).size, M[s].length, `an id is used twice in ${s}`);
  const modules = byId(M.modules), requirements = byId(M.requirements), criteria = byId(M.acceptance_criteria);
  for (const m of M.modules) assert.deepEqual([...m.requirements].sort(), M.requirements.filter(r => r.module_id === m.id).map(r => r.id).sort(), m.id);
  for (const r of M.requirements) { assert.ok(modules.has(r.module_id), r.id); assert.deepEqual([...r.acceptance_criteria].sort(), M.acceptance_criteria.filter(c => c.requirement_id === r.id).map(c => c.id).sort(), r.id); }
  for (const c of M.acceptance_criteria) assert.ok(requirements.has(c.requirement_id), c.id);
  for (const w of M.work_packages) for (const id of w.acceptance_criteria) assert.ok(criteria.has(id), `${w.id} ${id}`);
});

test('every requirement has a source, code that exists and a way to accept it', () => {
  for (const r of M.requirements) {
    assert.ok(r.source_ref && r.statement, r.id); assert.ok(r.acceptance_criteria.length, `${r.id} cannot be accepted by anything`);
    for (const f of r.implementation_refs) assert.ok(fs.existsSync(at(f)), `${r.id}: ${f} does not exist`);
    if (!r.implementation_refs.length) assert.equal(r.type, 'review', `${r.id} has no code`);
  }
});

test('nothing is called passed without a test that exists and evidence', () => {
  for (const c of M.acceptance_criteria) {
    assert.ok(c.criterion && c.verification_method && c.acceptance_owner && ['critical', 'normal'].includes(c.criticality), c.id);
    assert.ok(['PASSED', 'FAILED', 'NOT_RUN'].includes(c.status), `${c.id}: ${c.status}`);
    if (c.status === 'NOT_RUN') { assert.ok(c.reason, `${c.id}: say why it was not run`); assert.equal(c.evidence_ref, null, c.id); continue; }
    assert.ok(c.test_ref.length && c.evidence_ref, `${c.id} is ${c.status} without a test or evidence`); assert.ok(fs.existsSync(at(c.evidence_ref)), `${c.id}: ${c.evidence_ref} does not exist`);
    if (c.status === 'PASSED') for (const ref of c.test_ref.filter(r => r.startsWith('android/'))) assert.ok(read(c.evidence_ref).split('\n').some(l => l.includes(`\`${ref.split(' > ')[1]}\``) && /passed/i.test(l)), `${c.id}: the evidence does not say that ${ref} passed`);
    for (const ref of c.test_ref) {
      const [file, title] = ref.split(' > '); assert.ok(fs.existsSync(at(file)), `${c.id}: ${file} does not exist`);
      if (title) assert.ok(file.endsWith('.py') ? read(file).includes(`\ndef ${title}(`) : TESTS[file].includes(title), `${c.id}: no test called "${title}" in ${file}`);
    }
  }
});

test('every test serves a requirement', () => {
  const used = new Set(M.acceptance_criteria.flatMap(c => c.test_ref));
  for (const [file, list] of Object.entries(TESTS)) { assert.ok(list.length, file); if (file !== 'tests/manifest.test.mjs' && !used.has(file)) assert.deepEqual(list.filter(t => !used.has(`${file} > ${t}`)), [], `${file}: no requirement asks for these`); }
});

test('an open critical point keeps the project closed for release', () => {
  const open = M.acceptance_criteria.filter(c => c.criticality === 'critical' && c.status !== 'PASSED').map(c => c.id);
  assert.equal(M.project.gate, open.length ? 'NOT_READY_FOR_RELEASE' : 'READY'); assert.deepEqual([...M.project.blocking].sort(), open.sort());
  for (const r of M.releases) { assert.match(r.commit, /^[0-9a-f]{8,40}$/, r.id); if (open.length) assert.equal(r.status, 'TEST_BUILD', r.id); }
});
