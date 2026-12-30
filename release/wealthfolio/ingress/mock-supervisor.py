"""CI-only mock of the HA path-stripping proxy. Never copy into runtime."""
from aiohttp import web, ClientSession, DummyCookieJar
from multidict import CIMultiDict

PREFIX = "/api/hassio_ingress/ci-test-token"
ORIGIN = "http://127.0.0.1:18088"

async def handler(request):
    if request.path == "/":
        return web.Response(text=f'<iframe title="Wealthfolio" src="{PREFIX}/"></iframe>', content_type="text/html")
    if not request.path.startswith(PREFIX + "/"):
        raise web.HTTPNotFound()
    skip = {"host", "content-length", "connection", "transfer-encoding", "accept-encoding"}
    headers = CIMultiDict((k, v) for k,v in request.headers.items() if k.lower() not in skip)
    headers.update({"X-Ingress-Path": PREFIX, "X-Forwarded-Prefix": PREFIX,
                    "X-Forwarded-Host": "127.0.0.1:18088", "X-Forwarded-Proto": "http"})
    async with ClientSession(cookie_jar=DummyCookieJar(), auto_decompress=False) as session:
        async with session.request(request.method, "http://172.30.32.3:8099" + request.raw_path[len(PREFIX):],
                                   headers=headers, data=await request.read(), allow_redirects=False) as upstream:
            out = CIMultiDict((k,v) for k,v in upstream.headers.items()
                              if k.lower() not in {"content-length", "connection", "transfer-encoding"})
            response = web.StreamResponse(status=upstream.status, headers=out)
            await response.prepare(request)
            async for chunk in upstream.content.iter_chunked(65536):
                await response.write(chunk)
            await response.write_eof()
            return response

app = web.Application(client_max_size=16*1024*1024)
app.router.add_route("*", "/{path:.*}", handler)
web.run_app(app, host="0.0.0.0", port=18088, access_log=None)
