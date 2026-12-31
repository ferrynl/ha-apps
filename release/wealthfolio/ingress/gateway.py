"""Ingress-only HTTP boundary for the staged Wealthfolio wrapper."""
import re
from http.cookies import SimpleCookie
from aiohttp import ClientSession, ClientTimeout, DummyCookieJar, web
from multidict import CIMultiDict
from yarl import URL

PREFIX = re.compile(r"/api/hassio_ingress/[A-Za-z0-9_-]{1,256}\Z")
COOKIES = {"wf_session", "wf_browser"}
REQUEST_HEADERS = {
    "accept", "accept-language", "content-type", "content-length",
    "range", "if-range",
    "x-wf-profile-scope", "x-client-timezone", "origin",
}
RESPONSE_HEADERS = {
    "content-type", "content-encoding", "content-disposition", "cache-control",
    "etag", "last-modified", "vary", "accept-ranges", "content-range",
    "content-security-policy", "x-content-type-options", "referrer-policy",
    "permissions-policy", "retry-after", "set-cookie", "location", "x-frame-options",
}
SAFE = {"GET", "HEAD", "OPTIONS"}
CLIENT = web.AppKey("client", ClientSession)


def scope_cookie(value, prefix):
    cookie = SimpleCookie()
    cookie.load(value)
    if len(cookie) != 1:
        raise ValueError("Invalid cookie")
    name, morsel = next(iter(cookie.items()))
    if name not in COOKIES or morsel["path"] not in ("/", "/api"):
        raise ValueError("Unexpected upstream cookie")
    if morsel["domain"] or not morsel["httponly"]:
        raise ValueError("Unsafe upstream cookie attributes")
    morsel["path"] = prefix + morsel["path"]
    return morsel.OutputString()


def scope_csp(value):
    directives = [part.strip() for part in value.split(";") if part.strip()]
    ancestors = [p for p in directives if p.split()[0].lower() == "frame-ancestors"]
    if ancestors != ["frame-ancestors 'none'"]:
        raise ValueError("Unexpected upstream framing policy")
    return "; ".join("frame-ancestors 'self'" if p == ancestors[0] else p for p in directives)


def scope_location(value, prefix):
    url = URL(value, encoded=True)
    if (url.is_absolute() or url.host or not value.startswith("/") or
            value.startswith("//") or "\\" in value or "%" in url.raw_path or
            any(p in (".", "..") for p in url.raw_path.split("/"))):
        raise ValueError("Unsupported upstream redirect")
    return prefix + value


def create_app(allowed_origins, *, trusted_peer="172.30.32.2",
               upstream="http://127.0.0.1:8088"):
    """Test injection via keyword args only; production peer/origin wiring pending."""
    allowed_origins = frozenset(allowed_origins)
    if not allowed_origins:
        raise ValueError("At least one exact HA origin required")
    for origin in allowed_origins:
        u = URL(origin)
        if (u.scheme not in ("http", "https") or not u.host or u.user is not None
                or str(u.origin()) != origin):
            raise ValueError("Invalid HA origin")
    target = URL(upstream)
    app = web.Application()

    async def session_context(_):
        async with ClientSession(cookie_jar=DummyCookieJar(),
                                 auto_decompress=False,
                                 timeout=ClientTimeout(total=None, connect=10, sock_read=300)) as session:
            app[CLIENT] = session
            yield

    app.cleanup_ctx.append(session_context)

    async def proxy(request):
        peer = request.transport.get_extra_info("peername") if request.transport else None
        if not peer or peer[0] != trusted_peer:
            raise web.HTTPForbidden()
        prefixes = request.headers.getall("X-Ingress-Path", [])
        if len(prefixes) != 1 or not PREFIX.fullmatch(prefixes[0]):
            raise web.HTTPForbidden()
        prefix = prefixes[0]
        if request.headers.get("X-Forwarded-Prefix", prefix) != prefix:
            raise web.HTTPForbidden()
        protos = request.headers.getall("X-Forwarded-Proto", [])
        hosts = request.headers.getall("X-Forwarded-Host", [])
        if len(protos) != 1 or len(hosts) != 1:
            raise web.HTTPForbidden()
        proto, host = protos[0], hosts[0]
        origin = f"{proto}://{host}"
        if origin not in allowed_origins:
            raise web.HTTPForbidden()
        origins = request.headers.getall("Origin", [])
        if (origins and origins != [origin]) or (request.method not in SAFE and origins != [origin]):
            raise web.HTTPForbidden()
        if request.headers.get("Sec-Fetch-Site") not in (None, "same-origin", "none"):
            raise web.HTTPForbidden()
        if request.headers.get("Upgrade") or request.method not in {"GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"}:
            raise web.HTTPNotImplemented()
        if not request.raw_path.startswith("/") or request.raw_path.startswith("//"):
            raise web.HTTPBadRequest()
        headers = CIMultiDict((key, value) for key, value in request.headers.items()
                              if key.lower() in REQUEST_HEADERS)
        # Never pass HA ingress_session, HA authorization, or arbitrary forwarded headers.
        cookie = SimpleCookie()
        for name in COOKIES:
            if name in request.cookies:
                cookie[name] = request.cookies[name]
        if cookie:
            headers["Cookie"] = "; ".join(m.OutputString() for m in cookie.values())
        headers["Host"] = host
        headers["X-Forwarded-Proto"] = proto
        headers["Accept-Encoding"] = "identity"
        try:
            async with app[CLIENT].request(
                request.method, URL(str(target.origin()) + request.raw_path, encoded=True),
                headers=headers, data=request.content if request.can_read_body else None,
                allow_redirects=False,
            ) as response:
                out = CIMultiDict()
                try:
                    for key, value in response.headers.items():
                        k = key.lower()
                        if k not in RESPONSE_HEADERS:
                            continue
                        if k == "set-cookie":
                            value = scope_cookie(value, prefix)
                        elif k == "content-security-policy":
                            if request.path == "/addon-sandbox.html":
                                if "base-uri 'none'" not in value or "connect-src 'none'" not in value:
                                    raise ValueError("Unexpected sandbox CSP")
                            else:
                                value = scope_csp(value)
                        elif k == "location":
                            value = scope_location(value, prefix)
                        out.add(key, value)
                    if ("text/html" in response.headers.get("Content-Type", "").lower()
                            and request.path != "/addon-sandbox.html"):
                        # Require original, known CSP and uncompressed bounded HTML.
                        if out.get("X-Frame-Options", "").upper() == "DENY":
                            raise ValueError("Unexpected upstream frame policy")
                        if len(out.getall("Content-Security-Policy", [])) != 1:
                            raise ValueError("Missing or repeated upstream CSP")
                        if out.get("Content-Encoding", "identity") != "identity":
                            raise ValueError("Unexpected upstream encoding")
                        if request.method == "HEAD":
                            return web.Response(status=response.status, headers=out)
                        data = await read_bounded(response.content)
                        if len(data) > 2**20 or re.search(br"<base\b", data, re.I) or data.count(b"<head>") != 1:
                            raise ValueError("Unexpected HTML")
                        data = data.replace(b"<head>", b'<head><base href="' + prefix.encode() + b'/">', 1)
                        for key in ("ETag", "Last-Modified", "Content-Encoding"):
                            out.popall(key, None)
                        out["Cache-Control"] = "no-store"
                        return web.Response(status=response.status, headers=out, body=data)
                except (ValueError, KeyError):
                    raise web.HTTPBadGateway() from None
                outgoing = web.StreamResponse(status=response.status, headers=out)
                await outgoing.prepare(request)
                async for chunk in response.content.iter_chunked(65536):
                    await outgoing.write(chunk)
                await outgoing.write_eof()
                return outgoing
        except (OSError, TimeoutError):
            raise web.HTTPBadGateway() from None

    app.router.add_route("*", "/{path:.*}", proxy)
    return app


async def read_bounded(stream):
    data = bytearray()
    async for chunk in stream.iter_chunked(65536):
        data.extend(chunk)
        if len(data) > 2**20:
            raise ValueError("HTML exceeds limit")
    return bytes(data)
