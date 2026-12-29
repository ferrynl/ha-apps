# Wealthfolio

## Installatie en configuratie

Wealthfolio is een zelfstandige portfolio-app en staat los van Home Invest.
De app draait als eigen Home Assistant-add-on op basis van de officiële
multi-architecture Docker-image van Wealthfolio.

Vul vóór de eerste start de drie opties in:

- **secret_key**: genereer een unieke sleutel met `openssl rand -base64 32`.
- **auth_password_hash**: maak een Argon2id PHC-hash met de Argon2 CLI:
  `printf '%s' 'JE-EIGEN-WACHTWOORD' | argon2 'EEN-EIGEN-SALT-VAN-MINIMAAL-16-TEKENS' -id -e`.
  Plak de volledige uitvoer die begint met `$argon2id$`.
- **cors_allow_origins**: de exacte origin van de browser, inclusief schema en
  eventuele poort. Bijvoorbeeld `http://homeassistant.local:8088`. Geen pad of
  afsluitende slash. Meerdere origins mogen met komma's worden gescheiden.

Gebruik een sterk, uniek wachtwoord en deel de hash of mastersleutel nooit.
De add-on start niet zonder alle drie de waarden.

## Toegang

Open de webinterface via de knop **Open Web UI** in Home Assistant. De
webinterface gebruikt de gepubliceerde add-onpoort. Ingress is bewust
uitgeschakeld: de upstream webserver documenteert geen ondersteuning voor
Home Assistant's padgebaseerde ingress-proxy. Gebruik voor externe toegang een
HTTPS-reverse-proxy met toegangsbeperking en configureer de publieke origin
exact in `cors_allow_origins`. Stel de poort niet rechtstreeks open naar
internet.

## Opslag en herstel

Alle gegevens staan persistent onder `/data`. Maak een back-up van de
volledige add-on-data en bewaar de bijbehorende `secret_key` apart en veilig.
De upstream-documentatie beschrijft de bestanden, encryptie en herstelprocedure:
https://github.com/wealthfolio/wealthfolio/blob/main/docs/self-host/backups.md

## Updates

De add-on volgt een vastgepinde upstream-release. Maak vóór elke versie-update
een volledige back-up en controleer de release notes:
https://github.com/wealthfolio/wealthfolio/releases
