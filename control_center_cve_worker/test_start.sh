#!/usr/bin/env bash
set -euo pipefail

image="$1"
work="$(mktemp -d)"
name="cc-worker-test-$$"
cleanup() {
  if [[ $? != 0 ]]; then docker logs "$name" 2>&1 || true; fi
  docker rm -f "$name" >/dev/null 2>&1 || true
  if [[ -n "${server:-}" ]]; then kill "$server" 2>/dev/null || true; fi
  if [[ -d "$work/share/control-center-evidence" ]]; then
    docker run --rm --entrypoint /usr/local/bin/python -v "$work/share:/share" "$image" \
      -c 'import shutil; shutil.rmtree("/share/control-center-evidence")' || true
  fi
  rm -rf "$work"
}
trap cleanup EXIT
mkdir "$work/share"
chmod 0755 "$work/share"
python3 - "$work/docker.sock" <<'PY' &
import os
import socketserver
import sys
from http.server import BaseHTTPRequestHandler

class DockerInventory(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path != "/system/df":
            self.send_error(404)
            return
        data = b'{"Containers":[],"Images":[]}'
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

with socketserver.UnixStreamServer(sys.argv[1], DockerInventory) as server:
    os.chmod(sys.argv[1], 0o660)
    server.serve_forever()
PY
server=$!
for _ in {1..20}; do
  [[ -S "$work/docker.sock" ]] && break
  sleep .2
done
test -S "$work/docker.sock"
docker run -d --name "$name" --network none --env HOME=/root --env PATH=/usr/sbin:/usr/bin:/sbin:/bin \
  -v "$work/share:/share" -v "$work/docker.sock:/var/run/docker.sock" "$image" >/dev/null
check_worker() {
  for _ in {1..20}; do
    if docker exec --user 10001:10001 "$name" /usr/local/bin/python -c \
      'from pathlib import Path; from control_center.scan_control import ask_worker; assert ask_worker("status")["state"] == "idle"; assert ask_worker("status")["managed_controls"]; assert Path("/share/control-center-evidence/docker.json").is_file()' 2>/dev/null; then
      break
    fi
    sleep .5
  done
  docker exec --user 10001:10001 "$name" /usr/local/bin/python -c \
    'import json; from pathlib import Path; from control_center.scan_control import ask_worker; assert ask_worker("status")["state"] == "idle"; assert ask_worker("status")["managed_controls"]; assert Path("/share/control-center-evidence/docker.json").is_file(); p = Path("/share/control-center-evidence"); assert p.stat().st_uid == 10001; assert json.loads((p / "docker.json").read_text())["status"] == "partial"; assert "Uid:\t10001" in Path("/proc/1/status").read_text(); assert b"PATH=/usr/local/bin:/usr/bin:/bin" in Path("/proc/1/environ").read_bytes().split(b"\0"); assert Path("/usr/local/bin/trivy").is_file(); home = next(value[5:] for value in Path("/proc/1/environ").read_bytes().split(b"\0") if value.startswith(b"HOME=")); assert home.startswith(b"/tmp/control-center-worker-"); assert Path(home.decode()).stat().st_uid == 10001; assert ask_worker("clear")["state"] == "cleared"; assert json.loads((p / "cve.json").read_text())["apps"] == []'
}
check_worker
docker restart -t 1 "$name" >/dev/null
check_worker
