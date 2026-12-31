# Wealthfolio release staging

The live Home Assistant listing is `wealthfolio/`. Do not edit that directory for releases: it is promoted only after the registry release passes. This directory uses `candidate.yaml` instead of `config.yaml` so Supervisor cannot discover it as another app.

1. Copy the current release inputs here, update candidate metadata and wrapper image labels to the next version (the upstream source/image version is separately pinned for Ingress), changelog, documentation, and runtime/smoke tests if necessary. Keep the existing app slug and supported architectures.
2. Open a PR. The workflow checks release metadata, immutable versions, promotion regression tests, current anonymous pulls, and (for a new candidate) native build, runtime tests, SBOM and high/critical vulnerability gates. PRs cannot publish anything.
3. Only merge a green PR after real Home Assistant acceptance of the Ingress candidate. The main workflow rebuilds, scans and publishes the exact tested native images to unique staging tags, then creates the new version manifest only if GHCR reports HTTP 404. Any other status fails closed. It never replaces an existing version.
4. Two separate native jobs with clean anonymous Docker configurations verify the published manifest digest, pull their platform, and check version and architecture. Only then does the final job atomically commit the exact staged app files and `current.json` receipt to main.
5. The receipt contains the public version/digest, source commit and run ID. The current version remains unchanged if any pre-promotion step fails. A no-op candidate does not rebuild or publish anything.

If promotion fails after the registry tag has been created, **do not overwrite the tag**. Rerun the failed anonymous verification or promotion job in the same run while the successfully published digest is still available. If publication itself failed after creating the tag, stop and investigate the exact recorded digest, source artifacts, and run evidence before a maintainer recovery. A new release must use a new version. Do not remove an existing released tag to work around the gate.

The release workflow never needs a personal access token. Promotion uses the repository Actions token with narrowly scoped contents write permission only in the final gated job. If repository settings or branch rules prevent that push, it fails safely with the old listing still live. The workflow compares the tested files with the latest main state before promotion and refuses a non-fast-forward push.

The repository currently has no GitHub-enforced branch protection. Maintain appropriate required checks and restrict direct writes separately; the workflow is not a substitute for repository-level governance.
