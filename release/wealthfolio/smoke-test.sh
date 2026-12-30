#!/usr/bin/env bash
# Exercise the exact image with a root-owned Supervisor-like data mount.
set -euo pipefail

image="${1:?Usage: smoke-test.sh IMAGE}"
data="$(mktemp -d)"
name="wealthfolio-smoke-${RANDOM}"
password="$(openssl rand -hex 24)"
origin="http://127.0.0.1:18088"
base="$origin/api/hassio_ingress/ci-test-token"
network="wealthfolio-ingress-${RANDOM}"
proxy="$name-proxy"
docker network create --subnet 172.30.32.0/24 "$network" >/dev/null
cleanup() {
    docker rm -f "$name" "$proxy" >/dev/null 2>&1 || true
    docker network rm "$network" >/dev/null 2>&1 || true
    sudo rm -rf "$data"
}
trap cleanup EXIT
sudo chown root:root "$data"
sudo chmod 755 "$data"

options() {
    jq -n --arg password "$1" --arg hash "$2" --arg origin "$3" \
        '{password:$password, auth_password_hash:$hash, cors_allow_origins:$origin}' |
        sudo tee "$data/options.json" >/dev/null
    sudo chmod 600 "$data/options.json"
}
must_refuse() {
    if timeout 30 docker run --init --rm --name "$name" -v "$data:/data" "$image"; then
        echo "Expected startup to fail" >&2
        exit 1
    else
        local code=$?
        if [[ "$code" != 1 ]]; then
            echo "Unexpected startup failure exit code: $code" >&2
            exit 1
        fi
    fi
}
options '' '' "$origin"
must_refuse
options "$password" '' '*'
must_refuse
options "$password" '' "$origin"
docker run -d --name "$proxy" --network "$network" --ip 172.30.32.2 -p 127.0.0.1:18088:18088     -v "$(realpath "$(dirname "$0")/ingress/mock-supervisor.py"):/mock-supervisor.py:ro"     --entrypoint python3 "$image" /mock-supervisor.py >/dev/null

start() {
    docker run --init -d --name "$name" --network "$network" --ip 172.30.32.3 -v "$data:/data" "$image"
    for _ in {1..90}; do
        if curl -fsS "$base/api/v1/readyz" >/dev/null 2>&1; then return; fi
        if [[ "$(docker inspect -f '{{.State.Running}}' "$name")" != true ]]; then
            docker logs "$name"
            return 1
        fi
        sleep 2
    done
    docker logs "$name"
    return 1
}
login() {
    curl -fsS "$base/" >/dev/null
    [[ "$(curl -sS -o /dev/null -w '%{http_code}' "$base/api/v1/accounts")" == 401 ]]
    curl -fsS "$base/api/v1/auth/status" | jq -e '.requiresPassword == true'
    jq -n --arg password "$password" '{password:$password}' |
        curl -fsS -H 'Content-Type: application/json' -H "Origin: $origin" \
            -c "$cookies" --data-binary @- "$base/api/v1/auth/login" |
        jq -e '.authenticated == true'
    curl -fsS -b "$cookies" "$base/api/v1/accounts" >/dev/null
}
cookies="$(mktemp)"
trap 'rm -f "$cookies"; cleanup' EXIT
start
# A different container/bridge peer must not bypass Supervisor.
[[ "$(docker exec "$name" python3 -c 'import urllib.request,urllib.error
try: urllib.request.urlopen("http://127.0.0.1:8099/")
except urllib.error.HTTPError as e: print(e.code)')" == 403 ]]
WF_TEST_PASSWORD="$password" NODE_PATH="$(pwd)/tools/wealthfolio-configurator/node_modules"     node "$(dirname "$0")/ingress/browser-test.cjs"
login
docker top "$name" -eo pid,uid,args | awk '$2 == 1000 && $3 == "/usr/local/bin/wealthfolio-server" { found=1 } END { exit !found }'
sudo test -s "$data/wealthfolio/master.key"
[[ "$(sudo stat -c '%a:%u' "$data/wealthfolio/master.key")" == 600:1000 ]]
key_before="$(sudo sha256sum "$data/wealthfolio/master.key")"
account_id="$(curl -fsS -b "$cookies" -H "Origin: $origin" -H 'Content-Type: application/json' \
    --data '{"name":"HA smoke account","accountType":"SECURITIES","currency":"USD","isDefault":false,"isActive":true,"trackingMode":"TRANSACTIONS"}' \
    "$base/api/v1/accounts" | jq -er '.id')"

# Match Supervisor's init: true; verify SIGTERM completes without forced kill.
docker stop -t 60 "$name"
[[ "$(docker inspect -f '{{.State.ExitCode}}' "$name")" != 137 ]]
docker rm "$name"
# Verify the alternative hash-only configuration with the same password.
hash="$(printf '%s' "$password" | docker run --rm -i --entrypoint argon2 "$image" "$(openssl rand -hex 16)" -id -t 3 -m 16 -p 1 -e)"
options '' "$hash" "$origin"
start
login
[[ "$(sudo sha256sum "$data/wealthfolio/master.key")" == "$key_before" ]]
curl -fsS -b "$cookies" "$base/api/v1/accounts" |
    jq -e --arg id "$account_id" 'any(.[]; .id == $id and .name == "HA smoke account")'
docker stop -t 60 "$name"
docker rm "$name"
# A missing key after state has been created must fail closed.
sudo rm "$data/wealthfolio/master.key"
must_refuse
echo "PASS: authentication, Ingress iframe/API, UID, persistent account/key, restart and fail-closed startup."
