#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
image="${1:?published image required}"
work="$(mktemp -d)"
name="wf-config-test-${RANDOM}"
origin=http://127.0.0.1:18088
cleanup() { docker rm -f "$name" >/dev/null 2>&1 || true; sudo rm -rf "$work"; }
trap cleanup EXIT
# Synthetic test password only. No user secrets are processed in CI.
node - <<'JS' > "$work/options.json"
const c = require('./core.cjs');
(async () => {
  const pw = 'configurator-test-fixture-2026';
  console.log(JSON.stringify(c.config('hash',pw,await c.hash(pw),'http://127.0.0.1:18088')));
})().catch(err => { console.error(err.message); process.exitCode = 1; });
JS
sudo chown root:root "$work" "$work/options.json"
sudo chmod 755 "$work"
sudo chmod 600 "$work/options.json"
cookies="$(mktemp)"
trap 'rm -f "$cookies"; cleanup' EXIT
docker run --init -d --name "$name" -p 127.0.0.1:18088:8088 -v "$work:/data" "$image"
ready=false
for _ in {1..60}; do
  if curl -fsS "$origin/api/v1/readyz" >/dev/null 2>&1; then ready=true; break; fi
  test "$(docker inspect -f '{{.State.Running}}' "$name")" = true
  sleep 2
done
test "$ready" = true
test "$(curl -sS -o /dev/null -w '%{http_code}' "$origin/api/v1/accounts")" = 401
curl -fsS -H 'Content-Type: application/json' -H "Origin: $origin" \
  -c "$cookies" --data '{"password":"configurator-test-fixture-2026"}' \
  "$origin/api/v1/auth/login" | jq -e '.authenticated == true'
curl -fsS -b "$cookies" "$origin/api/v1/accounts" >/dev/null
echo 'PASS: generated Argon2id PHC accepted by published Wealthfolio and protected API.'
