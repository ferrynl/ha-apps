# Wealthfolio HA Ingress feasibility prototype

**Development only.** This directory is not installed or invoked by the stable addon, is not a release candidate, and cannot be used to claim working Ingress.

Issue: #187. Upstream: Wealthfolio v3.14.1 (commit `60ce4477a90067bbe70ace3e4b3af031a171a3b8`).

## Findings

- Live HA config uses `ingress: false`, a disabled-by-default host port and a direct HTTP web UI URL. It must not be changed before the replacement is verified.
- Frontend uses BrowserRouter without a basename, absolute API paths, root reloads, root asset/manifest URLs and root OIDC callback routes. A reverse proxy alone cannot make that work safely.
- Upstream HTTP CSP uses `frame-ancestors 'none'`; authentication uses `wf_session` (Path=/api) and `wf_browser` (Path=/). Both must be scoped to the current Ingress path. Never remove the entire CSP or disable upstream authentication.
- HA Core supplies X-Ingress-Path and X-Forwarded-Prefix when forwarding Ingress traffic. The proposed gateway requires the trusted immediate Supervisor peer, an exact configured external origin and an exact valid prefix. The actual Supervisor address/header behavior must be verified on a real HA OS instance before integration.
- The prototype proxies only HTTP to a fixed local upstream, has an explicit header/cookie allowlist, streams responses, blocks unsafe cross-origin requests, scopes root-relative redirects and cookies, and injects a base into known HTML. Unexpected framing policies and unsupported redirects fail closed. There is deliberately no executable entrypoint or exposed host port.

## Local tests

With Python and aiohttp installed:

```sh
cd tools/wealthfolio-ingress
python -m unittest -v
```

Ten tests use a mock upstream. They do not prove actual Wealthfolio authentication, frontend navigation, Supervisor behavior, browser CSP enforcement, WebSocket/OIDC support, or production security. No secrets or external services are used by the tests.

## Required before release

1. Build pinned upstream frontend from source. Add an Ingress-aware router basename, Vite asset base, API/profile/auth/SSE paths, reload/logout behavior and manifest links. Audit every absolute URL, service worker, dynamic asset, worker and OIDC callback. Do not regex-rewrite minified bundles or intercept the HA API at the root.
2. Integrate gateway with the wrapper process supervisor, loopback-only upstream bind, and authenticated Ingress-only config (no webui/host port), same app slug/data directory, sidebar entry, reliable internal health check. Explicitly decide unsupported upstream integrations and fail safely. Validate trusted headers and peer on HA OS, including local HTTP and external HTTPS.
3. Review all proxy behavior, including request framing, redirects, SSE lifetime, caching, client disconnects, CSP for sandboxed add-ons, cookies under token changes, CSRF, sensitive logs, and origin configuration. No wildcard origins or auth bypass.
4. Real browser and HA tests: install/update preserving data, sidebar and Open Web UI, login/logout, session and profile lock, deep link/reload, assets, imports/downloads, streaming, external HTTPS, deny direct or cross-origin access. Verify backup/restore.
5. Produce a new immutable wrapper version (separate from unchanged upstream version), with native AMD64/ARM64 builds, security scans and anonymous GHCR pulls. Use staged release gates (#186); never overwrite 3.14.1 or change live store metadata before verified publication.

Keep #187 open until release and actual Home Assistant acceptance evidence exist.
