#!/usr/bin/env python3
"""Stage and promote an immutable Wealthfolio release after CI verifies it."""
import argparse
import json
from pathlib import Path
import re
import shutil

import yaml

IMAGE = "ghcr.io/ferrynl/wealthfolio-addon"
FILES = ("config.yaml", "Dockerfile", "run.sh", "smoke-test.sh", "CHANGELOG.md",
         "DOCS.md", "README.md", "LICENSE")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
SHA = re.compile(r"[0-9a-f]{40}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version(value):
    require(isinstance(value, str) and VERSION.fullmatch(value), "Invalid release version")
    return tuple(map(int, value.split(".")))


def stage_path(root, filename):
    return root / "release" / "wealthfolio" / ("candidate.yaml" if filename == "config.yaml" else filename)


def read_config(path):
    cfg = yaml.safe_load(path.read_text())
    require(isinstance(cfg, dict), "Invalid config")
    version(cfg["version"])
    require(cfg["name"] == "Wealthfolio" and cfg["slug"] == "wealthfolio", "Wrong app")
    require(cfg["image"] == IMAGE and set(cfg["arch"]) == {"amd64", "aarch64"}, "Wrong image or architectures")
    require(set(cfg["options"]) == set(cfg["schema"]) ==
            {"password", "auth_password_hash", "cors_allow_origins"}, "Wrong auth options")
    require(cfg["ports"]["8088/tcp"] is None and cfg["webui"] == "http://[HOST]:[PORT:8088]", "Unexpected port")
    require(not cfg["ingress"] and cfg["apparmor"], "Unsafe ingress/AppArmor")
    require(not any(cfg.get(k) for k in ("privileged", "full_access", "docker_api", "host_network",
                                        "hassio_api", "homeassistant_api")), "Unexpected permissions")
    return cfg


def plan(root):
    root = Path(root)
    live = read_config(root / "wealthfolio/config.yaml")
    candidate = read_config(stage_path(root, "config.yaml"))
    current = json.loads((root / "release/wealthfolio/current.json").read_text())
    require(current["version"] == live["version"] and DIGEST.fullmatch(current["digest"]),
            "Current receipt does not match live release")
    require(current["image"] == IMAGE, "Wrong receipt image")
    require(SHA.fullmatch(current["source_commit"]) and re.fullmatch(r"[1-9][0-9]*", current["workflow_run"]),
            "Invalid current release evidence")
    for filename in FILES:
        require(stage_path(root, filename).is_file() and not stage_path(root, filename).is_symlink(),
                f"Missing or nonregular candidate input: {filename}")
    dockerfile = stage_path(root, "Dockerfile").read_text()
    target = candidate["version"]
    require(f"FROM wealthfolio/wealthfolio:{target}\n" in dockerfile, "Upstream pin must match candidate")
    require(f'io.hass.version="{target}"' in dockerfile, "HA image version must match candidate")
    require(f'org.opencontainers.image.version="{target}"' in dockerfile, "OCI version must match candidate")
    require(version(target) >= version(live["version"]), "Version downgrade not permitted")
    pending = target != live["version"]
    if not pending:
        for filename in FILES:
            require(stage_path(root, filename).read_bytes() == (root / "wealthfolio" / filename).read_bytes(),
                    f"Existing release is immutable; increase candidate version before changing {filename}")
    return {"pending": pending, "version": target, "live_version": live["version"],
            "live_digest": current["digest"]}


def promote(root, expected_version, digest, source, run_id):
    """Call only from the final gated job, after both clean anonymous native pulls."""
    root = Path(root)
    state = plan(root)
    require(state["pending"] and state["version"] == expected_version, "No matching pending release")
    require(DIGEST.fullmatch(digest), "Invalid verified manifest digest")
    require(SHA.fullmatch(source) and re.fullmatch(r"[1-9][0-9]*", run_id), "Invalid release evidence")
    # All checks before writes. The workflow commits these files atomically, never a partial remote state.
    for filename in FILES:
        shutil.copyfile(stage_path(root, filename), root / "wealthfolio" / filename)
    receipt = {"version": expected_version, "image": IMAGE, "digest": digest,
               "source_commit": source, "workflow_run": run_id}
    (root / "release/wealthfolio/current.json").write_text(json.dumps(receipt, indent=2) + "\n")
    require(not plan(root)["pending"], "Promotion did not produce matching live release")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("promote")
    p.add_argument("--version", required=True)
    p.add_argument("--digest", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if args.command == "plan":
        print(json.dumps(plan(args.root)))
    else:
        promote(args.root, args.version, args.digest, args.source, args.run_id)


if __name__ == "__main__":
    main()
