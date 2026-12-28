// Local stand-in for a deployed Apps Script web app, running the real google_sheets_sync.gs.
// It copies how Google serves web apps: POST or GET /macros/s/<id>/exec answers 302 to a one-time
// /macros/echo?user_content_key=... URL that returns the JSON (with Access-Control-Allow-Origin: *).
// A CORS preflight (OPTIONS) is refused, as Google does, so a client that sends one fails here too.
//
//   node gas_mock_server.js [port]      prints one JSON line {"url": ".../exec", "key": "..."} then serves
//
// Used by test_gas_live.py to prove gas_live_test.py and the app against the protocol before a live run.
const http = require('http');
const path = require('path');
const crypto = require('crypto');
const {load} = require('./gas_sync_selftest.js');

const port = Number(process.argv[2] || 0);
const gs = load(path.join(__dirname, 'google_sheets_sync.gs'), null);
const key = gs.newSyncKey();
const pending = new Map();

const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://localhost');
  const redirect = payload => {
    const token = crypto.randomBytes(12).toString('hex');
    pending.set(token, payload);
    // a browser applies the CORS check to the redirect itself, so it must carry the header (Google's does)
    res.writeHead(302, {Location: `/macros/echo?user_content_key=${token}`, 'Access-Control-Allow-Origin': '*'});
    res.end();
  };
  if (req.method === 'OPTIONS') { res.writeHead(405); return res.end(); }
  if (u.pathname === '/macros/s/MOCK/exec' && req.method === 'GET') return redirect(JSON.stringify(gs.get()));
  if (u.pathname === '/macros/s/MOCK/exec' && req.method === 'POST') {
    const chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => {
      let out;
      try { out = gs.post(Buffer.concat(chunks).toString('utf8')); } catch (err) { out = {ok: false, error: String(err)}; }
      redirect(JSON.stringify(out));
    });
    return;
  }
  if (u.pathname === '/macros/echo' && req.method === 'GET') {
    const token = u.searchParams.get('user_content_key');
    if (!pending.has(token)) { res.writeHead(404); return res.end('expired'); }
    const body = pending.get(token);
    pending.delete(token);
    res.writeHead(200, {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'});
    return res.end(body);
  }
  res.writeHead(404); res.end();
});

server.listen(port, '127.0.0.1', () => {
  const p = server.address().port;
  console.log(JSON.stringify({url: `http://127.0.0.1:${p}/macros/s/MOCK/exec`, key}));
});
