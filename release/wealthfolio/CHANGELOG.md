# Changelog

## 3.14.2 — Home Assistant wrapper (upstream 3.14.1)

- Stage native Home Assistant Ingress and a Wealthfolio sidebar entry.
- Remove direct web UI and host-port exposure; keep upstream authentication and app data.
- Build the frontend from the exact upstream v3.14.1 commit, adapting routes, assets and API requests to the Ingress prefix.
- Scope upstream session cookies to Ingress, enforce exact HA origins, retain sandbox CSP and stream API replies.
- Require native AMD64/ARM64 browser, security and anonymous registry checks before store promotion.
- Candidate only: not released until the associated checks and HA acceptance succeed.

## 3.14.1

- Initial standalone Home Assistant package for upstream Wealthfolio 3.14.1.
- Native AMD64 and ARM64 containers, tested before publishing.
- Persistent application data and automatically generated master key.
- Mandatory password authentication, restricted origins and optional port mapping.
- Documentation for HTTPS, installation, backup and recovery.
