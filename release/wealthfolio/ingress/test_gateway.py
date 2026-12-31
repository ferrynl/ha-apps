import unittest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from gateway import create_app, scope_cookie, scope_csp, scope_location

PREFIX = "/api/hassio_ingress/test-token"
ORIGIN = "https://ha.example.test"
HEADERS = {"X-Ingress-Path": PREFIX, "X-Forwarded-Prefix": PREFIX,
           "X-Forwarded-Proto": "https", "X-Forwarded-Host": "ha.example.test"}
CSP = "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self'"


class Policies(unittest.TestCase):
    def test_cookie(self):
        for path in ("/", "/api"):
            value = scope_cookie(f"wf_session=abc; HttpOnly; Secure; SameSite=Lax; Path={path}", PREFIX)
            self.assertIn("Path=" + PREFIX + path, value)
            self.assertIn("HttpOnly", value)
            self.assertIn("Secure", value)
            self.assertIn("SameSite=Lax", value)
        for value in ("ingress_session=x; HttpOnly; Path=/", "wf_session=x; Path=/",
                      "wf_session=x; HttpOnly; Domain=example.test; Path=/",
                      "wf_session=x; HttpOnly; Path=/bad"):
            with self.assertRaises(ValueError):
                scope_cookie(value, PREFIX)

    def test_csp(self):
        self.assertEqual(scope_csp(CSP), CSP.replace("frame-ancestors 'none'", "frame-ancestors 'self'"))
        for bad in ("default-src *", "frame-ancestors *", CSP + "; frame-ancestors *"):
            with self.assertRaises(ValueError):
                scope_csp(bad)

    def test_redirect(self):
        self.assertEqual(scope_location("/login?x=1", PREFIX), PREFIX + "/login?x=1")
        for value in ("//other.test/", "https://other.test/", "/../api", "/%2e%2e/api", "/\\other.test"):
            with self.assertRaises(ValueError):
                scope_location(value, PREFIX)

    def test_origin_config(self):
        for origin in ("*", "https://ha.example.test/path", "http://u@ha.example.test", "https://ha.example.test/"):
            with self.assertRaises(ValueError):
                create_app([origin])


class Gateway(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.seen = []
        upstream = web.Application()
        async def handler(request):
            self.seen.append((request.path_qs, dict(request.headers), await request.read()))
            if request.path == "/":
                return web.Response(text="<html><head></head><body>Wealthfolio</body></html>",
                                    content_type="text/html", headers={"Content-Security-Policy": CSP})
            if request.path == "/unknown-html":
                return web.Response(text="<html><head></head></html>", content_type="text/html")
            if request.path == "/redirect":
                return web.Response(status=302, headers={"Location": "/login"})
            if request.path == "/api/v1/events/stream":
                response = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
                await response.prepare(request)
                await response.write(b"data: ready\n\n")
                await response.write_eof()
                return response
            return web.Response(text="ok", headers={"Set-Cookie": "wf_session=abc; HttpOnly; Secure; SameSite=Lax; Path=/api"})
        upstream.router.add_route("*", "/{path:.*}", handler)
        self.server = TestServer(upstream)
        await self.server.start_server()
        self.client = TestClient(TestServer(create_app([ORIGIN], trusted_peer="127.0.0.1",
                                                       upstream=str(self.server.make_url("/")))))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()
        await self.server.close()

    async def test_html(self):
        r = await self.client.get("/", headers=HEADERS)
        self.assertEqual(r.status, 200)
        self.assertIn(f'<base href="{PREFIX}/">', await r.text())
        self.assertEqual(r.headers["Cache-Control"], "no-store")
        self.assertEqual(r.headers["Content-Security-Policy"], scope_csp(CSP))

    async def test_api_cookie_isolation(self):
        r = await self.client.post("/api/v1/login?test=1", data="test-body",
                                   headers={**HEADERS, "Origin": ORIGIN,
                                            "Cookie": "wf_browser=abc; ingress_session=HA-secret",
                                            "Authorization": "Bearer HA-secret",
                                            "X-WF-Profile-Scope": "test-profile"})
        self.assertEqual(r.status, 200)
        self.assertIn("Path=" + PREFIX + "/api", r.headers["Set-Cookie"])
        path, headers, body = self.seen[-1]
        self.assertEqual(path, "/api/v1/login?test=1")
        self.assertEqual(body, b"test-body")
        self.assertEqual(headers["Cookie"], "wf_browser=abc")
        self.assertNotIn("Authorization", headers)
        self.assertNotIn("HA-secret", str(headers))
        self.assertEqual(headers["X-WF-Profile-Scope"], "test-profile")

    async def test_reject_invalid_context(self):
        for headers in ({}, {**HEADERS, "X-Ingress-Path": "/bad"},
                        {**HEADERS, "X-Forwarded-Host": "attacker.test"},
                        {**HEADERS, "Origin": "https://attacker.test"}):
            r = await self.client.get("/", headers=headers)
            self.assertEqual(r.status, 403)
        self.assertEqual((await self.client.post("/api/v1/login", headers=HEADERS)).status, 403)
        self.assertEqual(self.seen, [])

    async def test_untrusted_peer(self):
        client = TestClient(TestServer(create_app([ORIGIN], upstream=str(self.server.make_url("/")))))
        await client.start_server()
        try:
            self.assertEqual((await client.get("/", headers=HEADERS)).status, 403)
            self.assertEqual(self.seen, [])
        finally:
            await client.close()

    async def test_stream_and_redirect(self):
        r = await self.client.get("/api/v1/events/stream", headers=HEADERS)
        self.assertEqual(r.headers["Content-Type"], "text/event-stream")
        self.assertEqual(await r.read(), b"data: ready\n\n")
        r = await self.client.get("/redirect", headers=HEADERS, allow_redirects=False)
        self.assertEqual(r.headers["Location"], PREFIX + "/login")

    async def test_unexpected_html_fails_closed(self):
        self.assertEqual((await self.client.get("/unknown-html", headers=HEADERS)).status, 502)


if __name__ == "__main__":
    unittest.main()
