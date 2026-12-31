# Twinkly-releases

- Publiceer nieuwe Twinkly-wijzigingen standaard eerst via `twinkly_beta/` in deze Home Assistant-appwinkel.
- Verhoog voor elke publicatie het bètanummer in `twinkly_beta/config.yaml` en voeg de wijzigingen toe aan `twinkly_beta/CHANGELOG.md`.
- Laat de GitHub-tests voor amd64 en aarch64 slagen voordat de update naar `main` gaat.
- Publiceer een stabiele Twinkly-update alleen als Ferry expliciet vraagt om de stabiele versie te publiceren.

# Wealthfolio releases

- Treat `wealthfolio/` as the live, verified app listing. Stage changes in `release/wealthfolio/` (use `candidate.yaml`, not `config.yaml`).
- Never overwrite an existing version or manually promote a candidate before native build, smoke tests, SBOM, security gates and clean anonymous AMD64/ARM64 pulls pass.
- Follow `release/wealthfolio/RELEASE-PROCESS.md`; the workflow promotes the staged files only after all gates succeed.
