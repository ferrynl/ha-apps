# Wealthfolio – installatie en gebruik

1. Voeg de [Ferry HA Apps-repository](https://github.com/ferrynl/ha-apps) toe
   aan Home Assistant OS of vernieuw je bestaande repository.
2. Installeer **Wealthfolio**. Home Invest blijft gewoon beschikbaar.
3. Open **Configuratie**. Kies een uniek wachtwoord van minstens 12 tekens in
   `password`, of vul een bestaande Argon2id PHC-hash in
   `auth_password_hash` in (maar nooit beide).
4. Vul in `cors_allow_origins` het exacte Home Assistant-browseradres in,
   bijvoorbeeld `https://smart-home.lol` of `http://homeassistant.local:8123`.
   Meerdere adressen: kommagescheiden, zonder spaties, pad of afsluitende slash.
5. Sla op en start de app. Gebruik **Open Web UI** of het zijmenu van Home
   Assistant; log in met je gekozen Wealthfolio-wachtwoord.

## Opties

- `password`: eigen wachtwoord. Supervisor bewaart opties in de appconfiguratie;
  dit is geen externe wachtwoordkluis. De wrapper maakt een Argon2id-hash
  zonder het wachtwoord in de commandoregel of logs te plaatsen.
- `auth_password_hash`: veiliger alternatief als je geen leesbaar wachtwoord
  in Supervisor-opties wilt bewaren. Gebruik een Argon2id PHC-hash, beginnend
  met `$argon2id$`. Bijvoorbeeld op een vertrouwde machine met Argon2 CLI:

  ```bash
  read -rs -p 'Wealthfolio password: ' PW; echo
  printf '%s' "$PW" | argon2 "$(openssl rand -hex 16)" -id -t 3 -m 16 -p 1 -e
  unset PW
  ```

  Plak uitsluitend de hash in deze optie en maak `password` leeg.
- `cors_allow_origins`: expliciete vertrouwde HTTP(S)-origins. Wildcards
  zijn niet toegestaan.

## Beveiliging en toegang

De app start niet zonder wachtwoord/hash of toegestane origin. Een unieke
encryptiesleutel wordt bij de eerste start gemaakt en blijft bewaard.
Wealthfolio draait als niet-rootgebruiker (UID/GID 1000); MCP staat uit.
De app heeft geen toegang tot de Home Assistant API, Docker API of hostnetwerk.

Ingress is de enige ondersteunde webtoegang. Geen hostpoort wordt gepubliceerd.
Gebruik HTTPS voor externe toegang via Home Assistant. HTTP over het LAN
versleutelt wachtwoord en gegevens niet. De wrapper controleert de exacte
HA-origin en de directe Supervisor-peer; Wealthfolio-authenticatie blijft aan.

## Gegevens, back-ups en updates

Alle Wealthfolio-data (profielen, databases, vault, add-ons en mastersleutel)
staan in de eigen Supervisor-datamap `/data/wealthfolio`. De SQLite-database
is niet standaard volledig versleuteld; de upstream secret vault is wel
versleuteld. Beveilig de host en houd back-ups versleuteld.

Maak een volledige Home Assistant-back-up inclusief deze app vóór upgrades,
bewaar een veilige externe kopie en test herstel. Bewaar ook het relevante
wachtwoord of de hash. Het bestand `master.key` is essentieel voor herstel;
zonder die sleutel kan versleutelde data onleesbaar zijn. De app maakt bij
bestaande data nooit automatisch een vervangende sleutel.

De wrapper volgt een expliciet vastgepinde upstream-release, niet `latest`.
Zie [release notes](https://github.com/wealthfolio/wealthfolio/releases/tag/v3.14.1)
en [upstream herstelhandleiding](https://github.com/wealthfolio/wealthfolio/blob/v3.14.1/docs/self-host/backups.md).

## Home Assistant Ingress (wrapper 3.14.2 candidate)

The upstream application is still version 3.14.1. The HA wrapper version is 3.14.2.
Open Wealthfolio using **Open Web UI** or the Wealthfolio sidebar panel. No direct
host port is published. Configure `cors_allow_origins` with the exact Home
Assistant HTTP(S) origins you actually use (for example
`https://smart-home.lol,http://homeassistant.local:8123` if both are applicable).
Do not specify the old port 8088, a wildcard, an Ingress path, or a trailing slash.
The gateway validates forwarded host/protocol and refuses non-Supervisor peers.
Use HTTPS remotely; do not open port 8088 or 8099 on your router or proxy.

Keep exactly one of `password` and `auth_password_hash`. Wealthfolio's own
authentication remains enabled. Existing `/data/wealthfolio` and its master key
are retained. Create a Home Assistant backup before updating; never uninstall
to update. Real HA OS acceptance must confirm sidebar, login, refresh, account
access and restoration before this candidate becomes stable. OIDC and direct
standalone access are not supported by this wrapper.
