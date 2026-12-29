# Wealthfolio – installatie en gebruik

1. Voeg de [Ferry HA Apps-repository](https://github.com/ferrynl/ha-apps) toe
   aan Home Assistant OS of vernieuw je bestaande repository.
2. Installeer **Wealthfolio**. Home Invest blijft gewoon beschikbaar.
3. Open **Configuratie**. Kies een uniek wachtwoord van minstens 12 tekens in
   `password`, of vul een bestaande Argon2id PHC-hash in
   `auth_password_hash` in (maar nooit beide).
4. Stel bij **Netwerk** de hostpoort voor `8088/tcp` in, bijvoorbeeld **8088**
   als die vrij is. Standaard staat de poort uit. Voor toegang via een
   HTTPS-proxy kan de hostpoort uit blijven als de proxy de app intern bereikt.
5. Vul in `cors_allow_origins` het exacte browseradres in, bijvoorbeeld
   `http://homeassistant.local:8088` of `https://wealthfolio.example.com`.
   Meerdere adressen: kommagescheiden, zonder spaties, pad of afsluitende slash.
6. Sla op en start de app. Gebruik **Open Web UI** bij lokale toegang, of open
   je ingestelde HTTPS-proxyadres. Log in met je gekozen Wealthfolio-wachtwoord.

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

Ingress is niet beschikbaar: de upstream UI gebruikt absolute paden en staat
embedding niet toe. De app draait in Home Assistant maar de webinterface opent
in een afzonderlijk browservenster. Zet de financiële app niet rechtstreeks
open naar internet. Gebruik voor gebruik buiten een vertrouwd lokaal netwerk
een HTTPS-reverse-proxy met toegangsbeperking en de juiste publieke origin.
HTTP over het LAN versleutelt wachtwoord en gegevens niet.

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
