/* SPDX-License-Identifier: AGPL-3.0-only */
const fs = require('node:fs');
const { createHash } = require('node:crypto');
const path = require('node:path');
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8');
const parts = {
  LIB: read('node_modules/hash-wasm/dist/argon2.umd.min.js'),
  CORE: read('core.cjs'),
  APP: read('app.js'),
  LICENSE: read('node_modules/hash-wasm/LICENSE').replace(/--/g, '—')
};
for (const name of ['LIB','CORE','APP']) {
  if (/<\/script/i.test(parts[name])) throw Error('Unsafe script terminator: ' + name);
}
const hashes = ['LIB','CORE','APP'].map(name => "'sha256-" + createHash('sha256').update(parts[name]).digest('base64') + "'");
parts.CSP = "default-src 'none'; script-src " + hashes.join(' ') + " 'wasm-unsafe-eval'; style-src 'unsafe-inline'; connect-src 'none'; img-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'";
const html = read('template.html').replace(/__(CSP|LIB|CORE|APP|LICENSE)__/g, (_, key) => parts[key]);
const out = path.join(__dirname, 'wealthfolio-configurator.html');
if (process.argv.includes('--check')) {
  if (fs.readFileSync(out, 'utf8') !== html) throw Error('Generated HTML is out of date');
} else fs.writeFileSync(out, html);
