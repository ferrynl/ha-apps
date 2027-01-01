# Ferry’s Home Assistant-apps

Voeg één keer [deze repository](https://github.com/ferrynl/ha-apps) toe aan de appstore van Home Assistant OS.

1. Open **Instellingen → Apps → App installeren → ⋮ → Repositories**.
2. Voeg `https://github.com/ferrynl/ha-apps` toe.
3. Kies in de appstore de gewenste app en klik op **Installeren**.

| App | Installatie en configuratie |
| --- | --- |
| Christmas Control Center | [Stabiele app](twinkly/DOCS.md) voor dagelijks gebruik. |
| Christmas Control Center Beta | Apart testkanaal voor de komende 2.x-verbeteringen, met eigen instellingen. |
| Home Invest | [Handleiding](portfolio/DOCS.md) |
| Wealthfolio | [Zelfstandige portefeuilletracker](wealthfolio/DOCS.md) · [Offline configuratiegenerator (NL/EN)](tools/wealthfolio-configurator/README.md) |
| Home Control Center | [Stabiele uitgave](ha_control_center_beta/DOCS.md) |
| HA-Bandwidth | [Handleiding](ha_bandwidth/DOCS.md) |
| HA SEO | [Bèta voor sitebeheer en SEO-audits](ha_seo/DOCS.md) |
| MyBanksFlow (amd64) | [Handleiding](mybanksflow/DOCS.md) |

## Overstappen vanaf een losse repository

Het aparte **Home Control Center (Zyxel Beta)**-testkanaal is beëindigd. Directe Zyxel-metingen zijn sinds stable 1.0.11 beschikbaar in [Home Control Center](ha_control_center_beta/DOCS.md). Volg de [migratie-instructies](ha_control_center_zyxel_beta/DOCS.md) als je de oude testapp nog geïnstalleerd hebt; verwijder niets voordat je je gegevens hebt veiliggesteld.

Home Assistant behandelt dezelfde app uit deze repository als een aparte installatie. Maak eerst een back-up van de oude app en exporteer waar mogelijk je appgegevens. Stop de oude app voordat je de nieuwe start om poortconflicten te voorkomen. Controleer de instellingen en gegevens in de nieuwe installatie voordat je de oude app of repository verwijdert.

## Updates

De centrale repository synchroniseert normaal gesproken elk kwartier de installatiemappen van de bronrepositories. Onder **Actions** kan de beheerder ook handmatig synchroniseren. Twinkly volgt gepubliceerde, geteste GitHub-releases per kanaal. Home Assistant toont een app-update wanneer de versie in de appconfiguratie is verhoogd.
