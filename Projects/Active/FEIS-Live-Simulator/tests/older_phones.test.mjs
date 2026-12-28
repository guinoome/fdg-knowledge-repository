import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

// Android 11 ships a web engine from 2020 (Chromium 83). Everything except the 3D drawing must run on it;
// where the 3D drawing cannot load, the flat one stays.
const TOO_NEW = [/\.at\(/, /Object\.hasOwn/, /\?\?=/, /\|\|=/, /&&=/, /replaceChildren/, /\.replaceAll\(/, /structuredClone/, /\.findLast/, /\.toSorted/, /\bstatic \{/, /(?<![\w'"`#&])#[a-z]\w*\s*[=(]/, /\bawait import\(.*\)\.then/, /<[^>]*\binert\b/];
const TOO_NEW_CSS = [/:has\(/, /@container/, /@layer/, /\bd?svh\b(?![^;]*;\s*\/\* over vh)/, /\binset:/, /color-mix/, /&:/];

test('the page keeps to what a phone from 2020 understands', () => {
  const files = fs.readdirSync('web/src', { recursive: true }).map(f => `web/src/${f}`.replace(/\\/g, '/')).filter(f => f.endsWith('.js') && !f.endsWith('scene3d.js'));
  assert.ok(files.length > 8);
  for (const file of files) for (const pattern of TOO_NEW) assert.doesNotMatch(fs.readFileSync(file, 'utf8'), pattern, file);
  for (const pattern of TOO_NEW_CSS) assert.doesNotMatch(fs.readFileSync('web/styles.css', 'utf8'), pattern);
});
