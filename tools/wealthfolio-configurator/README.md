# Wealthfolio Configuration Generator

[**Download the standalone HTML file**](wealthfolio-configurator.html) (use GitHub's raw/download button, then open the downloaded file locally in Edge, Chrome or another current WebAssembly-capable browser). No server, npm installation or internet required at runtime.

## Nederlands

1. Download `wealthfolio-configurator.html` van de geteste versie op GitHub en open het lokale bestand.
2. Kies Argon2id (aanbevolen), genereer of voer een uniek wachtwoord in. Bewaar dit wachtwoord in je wachtwoordmanager.
3. Vul het **werkelijke Wealthfolio-adres** in, bijvoorbeeld `http://homeassistant.local:8088` als je die hostpoort inschakelt, of je HTTPS-proxyadres. Gebruik voor meerdere vertrouwde origins een komma; geen pad, wildcard, query of slash.
4. Klik op **Maak configuratie**. Kopieer de hash naar `auth_password_hash`, laat `password` leeg en kopieer `cors_allow_origins`. Of kopieer/download de YAML en plak deze onder Home Assistant → Apps → Wealthfolio → Configuratie → Bewerken in YAML.
5. Sla op en start de app. Log in met het oorspronkelijke wachtwoord, niet de hash.

De leesbare wachtwoordmodus is optioneel. Gebruik bij die modus een leeg hashveld. YAML-export in deze modus bevat het leesbare wachtwoord; bewaar deze niet onbeveiligd. HTTPS is aanbevolen buiten een vertrouwd lokaal netwerk.

## English

Download and open the standalone HTML file locally, select Argon2id or plain password, create or enter your password and save it in a password manager. Enter the exact actual Wealthfolio HTTP(S) origin (including the configured non-default host port), comma-separated for multiple origins. Generate the configuration, copy the three values into the Home Assistant configuration or paste the downloaded YAML; leave the unused password field empty. Start the app and sign in using the original password, never the hash.

## Security / compatibility

- Uses browser cryptographic randomness with rejection sampling, fresh 16-byte salt, Argon2id v19, 64 MiB, 3 iterations, 1 lane, 32-byte output in PHC format.
- Pinned `hash-wasm@4.13.0` (MIT), built into the HTML; source, lockfile, MIT notice and reproducible build retained. No CDN, server, telemetry, form submission, storage, external network requests or runtime dependencies. CSP prohibits external requests and allows only the exact inline scripts and WebAssembly.
- Clipboard and exported YAML are controlled by the user; browser/OS clipboard history and downloads can retain secrets. Clear all data and close the window when done. JavaScript cannot guarantee secure memory erasure.
- Verified against [upstream authentication](https://github.com/wealthfolio/wealthfolio/blob/v3.14.1/apps/server/src/auth.rs), [configuration](https://github.com/wealthfolio/wealthfolio/blob/v3.14.1/apps/server/src/config.rs), and the [HA wrapper](../../wealthfolio/run.sh). HA YAML uses literal dollar signs (not Docker Compose interpolation). The current HA schema accepts empty strings for either authentication field; both explicit keys are exported and the wrapper rejects both populated or both empty.
- The generator is independent from the installed Docker image. Updating the tool alone does not publish or change the 3.14.1 image.

## Reproduce / test

Node.js 24:
```sh
npm ci --ignore-scripts
npm audit --audit-level=high
npm test
npm run build
npm run check
npx --no-install playwright install --with-deps chromium --only-shell
node browser-test.cjs
```
CI also tests the generated hash against the exact published image on native AMD64 and ARM64. Only synthetic test passwords are used. Source files are AGPL-3.0-only (see [app license](../../wealthfolio/LICENSE)); bundled hash-wasm is MIT (license included in standalone HTML).
