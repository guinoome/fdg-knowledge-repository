// A tiny file server for the tests, and the browser to run them in.
// Set PLAYWRIGHT_CORE to playwright-core's index.mjs and CHROMIUM to a browser program if they are not found by themselves.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../web');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.json': 'application/json' };

export function serve(root = WEB) {
  return new Promise(done => {
    const server = http.createServer((request, answer) => {
      const name = decodeURIComponent(request.url.split('?')[0]), file = path.join(root, name === '/' ? 'index.html' : name);
      if (!file.startsWith(root) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { answer.statusCode = 404; answer.end(); return; }
      answer.setHeader('content-type', TYPES[path.extname(file)] ?? 'application/octet-stream'); answer.setHeader('cache-control', 'no-store');
      fs.createReadStream(file).pipe(answer);
    }).listen(0, '127.0.0.1', () => done({ url: `http://127.0.0.1:${server.address().port}/`, close: () => server.close() }));
  });
}

export async function browser(args = []) {
  const { chromium } = await import(process.env.PLAYWRIGHT_CORE ? pathToFileURL(process.env.PLAYWRIGHT_CORE).href : 'playwright-core');
  return chromium.launch({ executablePath: process.env.CHROMIUM || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', ...args] });
}
