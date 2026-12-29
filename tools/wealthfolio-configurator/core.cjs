/* SPDX-License-Identifier: AGPL-3.0-only */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('hash-wasm'), require('node:crypto').webcrypto);
  else root.Configurator = factory(root.hashwasm, root.crypto);
})(globalThis, function (hashwasm, crypto) {
  'use strict';
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.!@#%+=';
  const params = Object.freeze({ parallelism: 1, iterations: 3, memorySize: 65536, hashLength: 32, outputType: 'encoded' });

  function password(length = 32) {
    if (!Number.isInteger(length) || length < 16 || length > 64) throw new Error('length');
    const limit = 256 - 256 % alphabet.length;
    let result = '';
    while (result.length < length) {
      const bytes = crypto.getRandomValues(new Uint8Array(128));
      for (const byte of bytes) {
        if (byte < limit && result.length < length) result += alphabet[byte % alphabet.length];
      }
      bytes.fill(0);
    }
    return result;
  }

  function validatePassword(value) {
    if (typeof value !== 'string' || [...value].length < 12 || [...value].length > 256 ||
        /[\u0000-\u001f\u007f-\u009f\u2028\u2029]/u.test(value)) throw new Error('password');
    return value;
  }

  function origins(value) {
    const entries = value.split(',').map(s => s.trim());
    if (!entries.length || entries.length > 32) throw new Error('origin');
    const results = entries.map(entry => {
      const match = /^(https?):\/\/(\[[0-9a-fA-F:]+\]|[A-Za-z0-9.-]+)(?::([0-9]{1,5}))?$/i.exec(entry);
      if (!match) throw new Error('origin');
      const host = match[2], port = match[3];
      if (port && (+port < 1 || +port > 65535)) throw new Error('origin');
      if (!host.startsWith('[') && (host.length > 253 ||
          !host.split('.').every(part => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(part)))) throw new Error('origin');
      let url;
      try { url = new URL(entry); } catch { throw new Error('origin'); }
      // Reject ambiguous abbreviated, octal or hex IPv4 syntax; canonicalize ordinary DNS/IPv6.
      if (!host.startsWith('[') && url.hostname !== host.toLowerCase()) throw new Error('origin');
      return url.origin;
    });
    return [...new Set(results)].join(',');
  }

  async function hash(value) {
    validatePassword(value);
    const salt = crypto.getRandomValues(new Uint8Array(16));
    try {
      return await hashwasm.argon2id({ password: value, salt, ...params });
    } finally { salt.fill(0); }
  }

  function config(mode, value, hashValue, originValue) {
    validatePassword(value);
    if (!['hash', 'password'].includes(mode)) throw new Error('mode');
    if (mode === 'hash' && !/^\$argon2id\$v=19\$m=65536,t=3,p=1\$[A-Za-z0-9+/]{22}\$[A-Za-z0-9+/]{43}$/.test(hashValue)) throw new Error('hash');
    return { password: mode === 'password' ? value : '', auth_password_hash: mode === 'hash' ? hashValue : '', cors_allow_origins: origins(originValue) };
  }

  const yaml = options => Object.entries(options).map(([key, value]) => key + ': ' + JSON.stringify(value)).join('\n') + '\n';
  return Object.freeze({ password, validatePassword, origins, hash, config, yaml, params });
});
