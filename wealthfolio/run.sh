#!/bin/sh
set -eu

OPTIONS_FILE="/data/options.json"

if [ ! -r "$OPTIONS_FILE" ]; then
  echo "FATAL: Home Assistant add-on options file is missing: $OPTIONS_FILE" >&2
  exit 1
fi

SECRET_KEY="$(jq -er '.secret_key | strings | select(length > 0)' "$OPTIONS_FILE" 2>/dev/null || true)"
PASSWORD_HASH="$(jq -er '.auth_password_hash | strings | select(startswith("$argon2id$"))' "$OPTIONS_FILE" 2>/dev/null || true)"
CORS_ORIGINS="$(jq -er '.cors_allow_origins | strings | select(length > 0)' "$OPTIONS_FILE" 2>/dev/null || true)"

if [ -z "$SECRET_KEY" ]; then
  echo "FATAL: Configure a base64-encoded 32-byte secret_key in the add-on options." >&2
  exit 1
fi
if [ -z "$PASSWORD_HASH" ]; then
  echo "FATAL: Configure an Argon2id PHC auth_password_hash in the add-on options." >&2
  exit 1
fi
if [ -z "$CORS_ORIGINS" ]; then
  echo "FATAL: Configure cors_allow_origins with the exact browser origin(s) used to access Wealthfolio." >&2
  exit 1
fi

export WF_LISTEN_ADDR="0.0.0.0:8088"
export WF_DATA_DIR="/data"
export WF_DB_PATH="/data/wealthfolio.db"
export WF_SECRET_KEY="$SECRET_KEY"
export WF_AUTH_PASSWORD_HASH="$PASSWORD_HASH"
export WF_CORS_ALLOW_ORIGINS="$CORS_ORIGINS"
export WF_COOKIE_SECURE="auto"
export WF_MCP_ENABLED="false"

exec su-exec 1000:1000 /usr/local/bin/wealthfolio-server
