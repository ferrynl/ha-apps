#!/bin/sh
set -eu
umask 077

fail() {
    echo "FATAL: $1" >&2
    exit 1
}

options=/data/options.json
data=/data/wealthfolio
key_file="$data/master.key"

[ -r "$options" ] || fail "Home Assistant options.json is missing."
jq -e 'type == "object"' "$options" >/dev/null 2>&1 || fail "Invalid options.json."

# Use the hash as-is, or derive one without passing a password in argv.
password_length="$(jq -er '(.password // "") | strings | length' "$options")"
password_hash="$(jq -er '(.auth_password_hash // "") | strings' "$options")"
cors_origins="$(jq -er '(.cors_allow_origins // "") | strings' "$options")"

if [ "$password_length" -gt 0 ] && [ -n "$password_hash" ]; then
    fail "Set either password or auth_password_hash, not both."
fi
if [ "$password_length" -gt 0 ]; then
    [ "$password_length" -ge 12 ] || fail "Choose a password of at least 12 characters."
    salt="$(head -c 18 /dev/urandom | base64)"
    password_hash="$(jq -rj '.password' "$options" | argon2 "$salt" -id -t 3 -m 16 -p 1 -e)"
fi
printf '%s' "$password_hash" | grep -Eq '^[$]argon2id[$]v=19[$]m=[0-9]+,t=[0-9]+,p=[0-9]+[$][A-Za-z0-9+/]+[$][A-Za-z0-9+/]+ ||
    fail "Configure a password or a valid Argon2id PHC hash."
# Require explicit origins; never allow wildcard CORS or URLs containing paths.
printf '%s' "$cors_origins" | jq -eRs 'split(",") | length > 0 and all(.[]; test("^https?://([A-Za-z0-9.-]+|\\[[0-9A-Fa-f:]+\\])(:[0-9]{1,5})?$"))' >/dev/null ||
    fail "Set cors_allow_origins to comma-separated exact HTTP(S) origins without spaces or paths."

# Supervisor's /data may be root-owned. Only the dedicated app directory
# is made writable; never recursively change ownership of Supervisor files.
[ ! -L "$data" ] || fail "Data directory must not be a symbolic link."
mkdir -p "$data"
chown 1000:1000 "$data"
chmod 0700 "$data"
[ ! -L "$key_file" ] || fail "Master key must not be a symbolic link."
if [ ! -e "$key_file" ]; then
    # Never silently replace an absent key on an existing installation.
    [ -z "$(ls -A "$data")" ] || fail "Master key missing from existing data; restore the matching backup."
    # The child shell, not the parent, must expand its positional argument.
    # shellcheck disable=SC2016
    su-exec 1000:1000 sh -c 'umask 077; head -c 32 /dev/urandom | base64 > "$1"' sh "$key_file"
fi
[ -f "$key_file" ] || fail "Master key file is not a regular file."
chmod 0600 "$key_file"
chown 1000:1000 "$key_file"
key_text="$(su-exec 1000:1000 cat "$key_file")"
printf '%s' "$key_text" | grep -Eq '^[A-Za-z0-9+/]{43}=

unset WF_SECRET_KEY
export WF_SECRET_KEY_FILE="$key_file"
export WF_LISTEN_ADDR="0.0.0.0:8088"
export WF_DATA_DIR="$data"
export WF_DB_PATH="$data/wealthfolio.db"
export WF_AUTH_REQUIRED="true"
export WF_AUTH_PASSWORD_HASH="$password_hash"
export WF_CORS_ALLOW_ORIGINS="$cors_origins"
export WF_COOKIE_SECURE="auto"
export WF_MCP_ENABLED="false"

exec su-exec 1000:1000 /usr/local/bin/wealthfolio-server
 ||
    fail "Configure a password or a valid Argon2id PHC hash."
# Require explicit origins; never allow wildcard CORS or URLs containing paths.
printf '%s' "$cors_origins" | jq -eRs 'split(",") | length > 0 and all(.[]; test("^https?://([A-Za-z0-9.-]+|\\[[0-9A-Fa-f:]+\\])(:[0-9]{1,5})?$"))' >/dev/null ||
    fail "Set cors_allow_origins to comma-separated exact HTTP(S) origins without spaces or paths."

# Supervisor's /data may be root-owned. Only the dedicated app directory
# is made writable; never recursively change ownership of Supervisor files.
[ ! -L "$data" ] || fail "Data directory must not be a symbolic link."
mkdir -p "$data"
chown 1000:1000 "$data"
chmod 0700 "$data"
[ ! -L "$key_file" ] || fail "Master key must not be a symbolic link."
if [ ! -e "$key_file" ]; then
    # Never silently replace an absent key on an existing installation.
    [ -z "$(ls -A "$data")" ] || fail "Master key missing from existing data; restore the matching backup."
    su-exec 1000:1000 sh -c 'umask 077; head -c 32 /dev/urandom | base64 > "$1"' sh "$key_file"
fi
[ -f "$key_file" ] || fail "Master key file is not a regular file."
chmod 0600 "$key_file"
chown 1000:1000 "$key_file"
su-exec 1000:1000 sh -c 'test "$(base64 -d "$1" | wc -c)" -eq 32' sh "$key_file" ||
    fail "Stored master key is invalid; restore the matching backup."

unset WF_SECRET_KEY
export WF_SECRET_KEY_FILE="$key_file"
export WF_LISTEN_ADDR="0.0.0.0:8088"
export WF_DATA_DIR="$data"
export WF_DB_PATH="$data/wealthfolio.db"
export WF_AUTH_REQUIRED="true"
export WF_AUTH_PASSWORD_HASH="$password_hash"
export WF_CORS_ALLOW_ORIGINS="$cors_origins"
export WF_COOKIE_SECURE="auto"
export WF_MCP_ENABLED="false"

exec su-exec 1000:1000 /usr/local/bin/wealthfolio-server
 ||
    fail "Stored master key is invalid; restore the matching backup."
unset key_text

unset WF_SECRET_KEY
export WF_SECRET_KEY_FILE="$key_file"
export WF_LISTEN_ADDR="0.0.0.0:8088"
export WF_DATA_DIR="$data"
export WF_DB_PATH="$data/wealthfolio.db"
export WF_AUTH_REQUIRED="true"
export WF_AUTH_PASSWORD_HASH="$password_hash"
export WF_CORS_ALLOW_ORIGINS="$cors_origins"
export WF_COOKIE_SECURE="auto"
export WF_MCP_ENABLED="false"

exec su-exec 1000:1000 /usr/local/bin/wealthfolio-server
 ||
    fail "Configure a password or a valid Argon2id PHC hash."
# Require explicit origins; never allow wildcard CORS or URLs containing paths.
printf '%s' "$cors_origins" | jq -eRs 'split(",") | length > 0 and all(.[]; test("^https?://([A-Za-z0-9.-]+|\\[[0-9A-Fa-f:]+\\])(:[0-9]{1,5})?$"))' >/dev/null ||
    fail "Set cors_allow_origins to comma-separated exact HTTP(S) origins without spaces or paths."

# Supervisor's /data may be root-owned. Only the dedicated app directory
# is made writable; never recursively change ownership of Supervisor files.
[ ! -L "$data" ] || fail "Data directory must not be a symbolic link."
mkdir -p "$data"
chown 1000:1000 "$data"
chmod 0700 "$data"
[ ! -L "$key_file" ] || fail "Master key must not be a symbolic link."
if [ ! -e "$key_file" ]; then
    # Never silently replace an absent key on an existing installation.
    [ -z "$(ls -A "$data")" ] || fail "Master key missing from existing data; restore the matching backup."
    su-exec 1000:1000 sh -c 'umask 077; head -c 32 /dev/urandom | base64 > "$1"' sh "$key_file"
fi
[ -f "$key_file" ] || fail "Master key file is not a regular file."
chmod 0600 "$key_file"
chown 1000:1000 "$key_file"
su-exec 1000:1000 sh -c 'test "$(base64 -d "$1" | wc -c)" -eq 32' sh "$key_file" ||
    fail "Stored master key is invalid; restore the matching backup."

unset WF_SECRET_KEY
export WF_SECRET_KEY_FILE="$key_file"
export WF_LISTEN_ADDR="0.0.0.0:8088"
export WF_DATA_DIR="$data"
export WF_DB_PATH="$data/wealthfolio.db"
export WF_AUTH_REQUIRED="true"
export WF_AUTH_PASSWORD_HASH="$password_hash"
export WF_CORS_ALLOW_ORIGINS="$cors_origins"
export WF_COOKIE_SECURE="auto"
export WF_MCP_ENABLED="false"

exec su-exec 1000:1000 /usr/local/bin/wealthfolio-server
