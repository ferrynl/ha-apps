# Wealthfolio for Home Assistant

Wealthfolio is a separate Home Assistant add-on based on the official
[Wealthfolio self-hosted Docker image](https://github.com/wealthfolio/wealthfolio).
It does not replace or modify Home Invest.

## Installation

1. Add or refresh the Ferry Home Assistant add-on repository:
   `https://github.com/ferrynl/ha-apps`
2. Install **Wealthfolio**.
3. Open the add-on configuration and set all three required options:
   - `secret_key`: a unique base64-encoded 32-byte master key.
   - `auth_password_hash`: an Argon2id PHC password hash.
   - `cors_allow_origins`: comma-separated exact browser origins, including
     scheme and port, with no path or trailing slash.
4. Save, start the add-on and open the web interface from its add-on page.

Generate a master key on a trusted machine:

```sh
openssl rand -base64 32
```

Generate an Argon2id password hash using the Argon2 CLI:

```sh
printf '%s' 'CHOOSE-A-LONG-UNIQUE-PASSWORD' | argon2 'USE-A-UNIQUE-SALT-OF-AT-LEAST-16-CHARS' -id -e
```

Use the full output beginning with `$argon2id$` as `auth_password_hash`.
Do not use the example password or salt literally. Store the master key and
password securely. Do not put either value in GitHub, screenshots, logs or
support messages.

For example, if you open Wealthfolio at
`http://homeassistant.local:8088`, set `cors_allow_origins` to exactly
`http://homeassistant.local:8088`. If you use an IP address, a different port
or an HTTPS reverse proxy, use that exact origin instead. Multiple origins can
be comma-separated.

## Data and security

- All Wealthfolio profiles, SQLite databases, the encrypted secrets vault and
  add-ons persist in the add-on's `/data` directory.
- The upstream server runs as UID/GID 1000:1000. The wrapper reads Supervisor
  options, then drops privileges before starting Wealthfolio.
- Password authentication is mandatory. The add-on refuses to start if the
  master key, Argon2id hash or allowed origin is missing.
- MCP access is disabled by default.
- The web port is exposed on the Home Assistant host. Do not expose it directly
  to the public internet. For remote access, put it behind HTTPS and a trusted
  reverse proxy, restrict access with your identity/access controls, and set
  `cors_allow_origins` to the public HTTPS origin.
- Keep the master key separately from data backups. Losing it can make the
  encrypted secrets vault unrecoverable.

## Backups and upgrades

Back up the complete add-on data directory, including `profiles.json`,
`profiles.json.bak`, `profiles/`, the legacy database if present, and
`secrets.json`. Keep the matching master key in a separately protected
recovery location. Test restoration before relying on a backup.

The add-on image is pinned to the upstream Wealthfolio release shown in
`config.yaml`. Review the upstream release notes before upgrading. Database
migrations run automatically at startup; make a backup first.

## Upstream documentation

- [Wealthfolio releases](https://github.com/wealthfolio/wealthfolio/releases)
- [Self-hosting and Docker](https://github.com/wealthfolio/wealthfolio/blob/main/docs/self-host/README.md)
- [Backups and recovery](https://github.com/wealthfolio/wealthfolio/blob/main/docs/self-host/backups.md)
