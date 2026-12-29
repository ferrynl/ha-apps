/* SPDX-License-Identifier: AGPL-3.0-only */
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const fs = require('node:fs/promises');
const { argon2Verify } = require('hash-wasm');
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, headless: true });
  try {
    const context = await browser.newContext({ offline: true, acceptDownloads: true });
    const page = await context.newPage();
    const external = [], errors = [];
    page.on('request', request => { if (/^https?:/i.test(request.url())) external.push(request.url()); });
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(pathToFileURL(path.join(__dirname,'wealthfolio-configurator.html')).href);
    await page.locator('#generate').click();
    assert.match(await page.locator('#status').innerText(), /12–256/);
    await page.locator('#random').click();
    const password = await page.locator('#pw').inputValue();
    assert.equal(password.length,32);
    await page.locator('#origins').fill('https://*.example.com');
    await page.locator('#generate').click();
    assert.match(await page.locator('#status').innerText(), /HTTP/);
    await page.locator('#origins').fill('http://homeassistant.local:8088,https://example.com');
    await page.locator('#generate').click();
    await page.waitForFunction(() => document.getElementById('outHash').value.startsWith('$argon2id$'));
    const hash = await page.locator('#outHash').inputValue();
    assert.equal(await argon2Verify({password,hash}), true);
    assert.equal(await page.locator('#outPassword').inputValue(),'');
    assert.equal(await page.locator('#outOrigins').inputValue(),'http://homeassistant.local:8088,https://example.com');
    assert(!(await page.locator('#yaml').inputValue()).includes(password));
    const [download] = await Promise.all([page.waitForEvent('download'),page.locator('#download').click()]);
    assert.equal(download.suggestedFilename(),'wealthfolio-config.yaml');
    assert.equal(await fs.readFile(await download.path(),'utf8'),await page.locator('#yaml').inputValue());
    await page.locator('#copyYaml').click();
    // Headless OS clipboard support varies. Verify successful copy if available, otherwise a visible fallback.
    await page.waitForFunction(() => /Gekopieerd|Kopiëren is geblokkeerd/.test(document.getElementById('status').textContent));
    await page.locator('#language').selectOption('en');
    assert.match(await page.locator('h1').innerText(),/configuration/);
    await page.locator('input[value=password]').check();
    assert.equal(await page.locator('#outHash').inputValue(),'');
    await page.locator('#generate').click();
    assert.equal(await page.locator('#outPassword').inputValue(),password);
    assert(!(await page.locator('#yaml').inputValue()).includes(password));
    await page.locator('#showYaml').click();
    assert((await page.locator('#yaml').inputValue()).includes(password));
    await page.locator('#clear').click();
    for (const id of ['pw','origins','outPassword','outHash','outOrigins','yaml']) assert.equal(await page.locator('#'+id).inputValue(),'');
    assert.equal(await page.locator('#copyYaml').isDisabled(),true);
    assert.deepEqual(external,[]); assert.deepEqual(errors,[]);
    console.log('PASS: offline browser, hash verification, CORS validation, bilingual UI, YAML download, copy action, invalidation and clearing; zero HTTP(S) requests.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
