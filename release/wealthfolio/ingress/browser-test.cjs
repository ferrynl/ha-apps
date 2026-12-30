const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const origin = "http://127.0.0.1:18088";
  const prefix = "/api/hassio_ingress/ci-test-token/";
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    const escapes = [];
    page.on("request", r => {
      const url = new URL(r.url());
      if (url.origin === origin && url.pathname !== "/" && !url.pathname.startsWith(prefix))
        escapes.push(url.pathname);
      if (url.origin === origin && url.pathname === "/" && r.frame() !== page.mainFrame())
        escapes.push("frame navigated to HA root");
    });
    const unexpected = [];
    page.on("response", r => {
      if (r.url().startsWith(origin + prefix) && r.status() >= 500) unexpected.push(r.status());
    });
    await page.goto(origin);
    const frame = page.frameLocator('iframe[title="Wealthfolio"]');
    const password = frame.locator('input[type="password"]').first();
    await password.waitFor({ timeout: 60000 });
    await password.fill(process.env.WF_TEST_PASSWORD);
    const login = page.waitForResponse(r => r.url() === origin + prefix + "api/v1/auth/login" && r.request().method() === "POST");
    await password.press("Enter");
    assert.equal((await login).status(), 200);
    await frame.locator('input[type="password"]').first().waitFor({state:"hidden",timeout:60000});
    const child = page.frames().find(f=>f.url().startsWith(origin + prefix));
    assert(child, "Missing scoped application frame");
    await child.goto(origin + prefix + "accounts");
    await child.waitForLoadState("domcontentloaded");
    const me = await child.evaluate(async () => {
      const response = await fetch(new URL("api/v1/auth/me", document.baseURI));
      return response.status;
    });
    assert.equal(me, 200);
    assert.deepEqual(escapes, [], "App attempted to escape Ingress path");
    assert.deepEqual(unexpected, [], "Ingress returned server errors");
    assert((await child.locator("body").innerText()).trim().length > 0);
    console.log("PASS: real browser iframe login, scoped API, deep link and no root escapes");
  } finally { await browser.close(); }
})().catch(err => { console.error(err.message); process.exitCode = 1; });
