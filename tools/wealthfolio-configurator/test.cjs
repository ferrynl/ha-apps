/* SPDX-License-Identifier: AGPL-3.0-only */
const test = require('node:test');
const assert = require('node:assert/strict');
const { argon2Sync } = require('node:crypto');
const { argon2Verify } = require('hash-wasm');
const c = require('./core.cjs');
const pw = 'correct horse battery staple';

test('cryptographic password length and alphabet; bounds', () => {
  const values = new Set(Array.from({ length: 64 }, () => c.password(32)));
  assert.equal(values.size, 64);
  for (const value of values) assert.match(value, /^[A-Za-z0-9._!@#%+=-]{32}$/);
  assert.throws(() => c.password(15));
  assert.throws(() => c.password(65));
  assert.throws(() => c.validatePassword('short'));
  assert.throws(() => c.validatePassword('correct horse\nbattery staple'));
});
test('canonical exact HTTP origins and rejection of unsafe input', () => {
  assert.equal(c.origins('http://HomeAssistant.LOCAL:8088, https://example.com:443,https://example.com'), 'http://homeassistant.local:8088,https://example.com');
  assert.equal(c.origins('http://[2001:DB8::1]:8088,http://192.168.1.2:8088'), 'http://[2001:db8::1]:8088,http://192.168.1.2:8088');
  for (const value of ['', '*', 'https://*.example.com', 'https://example.com/', 'https://example.com/path', 'https://example.com?x=1', 'https://example.com#fragment', 'https://user@example.com', 'ftp://example.com', 'http://localhost:65536','http://localhost:0','http://127.1','http://0x7f000001','http://bad..example','http://-bad.example','http://example.com,','http://example.com\\evil','http://[invalid]']) assert.throws(() => c.origins(value), value);
});
test('upstream 3.14.1 regression vector and independent Node Argon2id verification', async () => {
  const vector = '$argon2id$v=19$m=4096,t=3,p=1$d2VhbHRoZm9saW8tc2FsdA$H+IzgsqdErEeLxJGkDfCqgOLLhq9LURZCFy+YZAygFg';
  assert.equal(await argon2Verify({password:pw,hash:vector}), true);
  const a = await c.hash(pw), b = await c.hash(pw);
  assert.notEqual(a,b);
  for (const encoded of [a,b]) {
    const [,algorithm,version,parameters,salt,digest] = encoded.split('$');
    assert.equal(algorithm,'argon2id'); assert.equal(version,'v=19'); assert.equal(parameters,'m=65536,t=3,p=1');
    assert.equal(Buffer.from(salt,'base64').length,16);
    const independent = argon2Sync('argon2id',{message:Buffer.from(pw),nonce:Buffer.from(salt,'base64'),parallelism:1,tagLength:32,memory:65536,passes:3});
    assert.deepEqual(independent,Buffer.from(digest,'base64'));
    assert.equal(await argon2Verify({password:pw+'!',hash:encoded}), false);
  }
  const options = c.config('hash',pw,a,'https://example.com');
  assert.equal(options.password,''); assert.equal(options.auth_password_hash,a);
  assert(!c.yaml(options).includes(pw));
  assert(c.yaml(options).includes('$argon2id$'));
  assert.throws(()=>c.config('hash',pw,'bad','https://example.com'));
});
test('plaintext configuration leaves hash empty and YAML safely quotes values', () => {
  const input = 'abc: "#$!\\123456';
  const options = c.config('password',input,'','http://localhost:8088');
  assert.equal(options.auth_password_hash,'');
  const parsed = Object.fromEntries(c.yaml(options).trimEnd().split('\n').map(line=>{const i=line.indexOf(': ');return [line.slice(0,i),JSON.parse(line.slice(i+2))]}));
  assert.deepEqual(parsed,options);
});
