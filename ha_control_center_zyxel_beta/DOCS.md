# Home Control Center (Zyxel Beta) — beëindigd testkanaal

De aparte Zyxel Beta-app is niet langer een actieve installatieoptie. De directe Zyxel WAN-metingen zijn sinds stable **1.0.11** geïntegreerd in [Home Control Center](../ha_control_center_beta/DOCS.md).

## Als de oude beta nog geïnstalleerd is

De beta heeft een eigen appslug en opslag; het verwijderen van de appstorevermelding migreert geen instellingen of meetgegevens en verwijdert geen lokale appdata.

1. Maak eerst een Home Assistant-back-up inclusief de oude beta en bewaar beschikbare exports. Bewaar deze buiten de beta-installatie.
2. Gebruik de stabiele Home Control Center-app (slug `ha_control_center_beta`, stage `stable`). Stop de oude testapp voordat je eventueel dezelfde collectors opnieuw start.
3. Controleer in de stabiele app **Netwerk & apparaten → Netwerkinstellingen → Modem → Direct via Zyxel** en test of beide WAN-tellers binnenkomen. Herstel instellingen indien nodig, zonder wachtwoorden openbaar te delen.
4. Controleer dat de gewenste historische meetgegevens beschikbaar zijn. Er is geen automatische overdracht van de afzonderlijke beta-opslag aangetoond. Bewaar de beta en back-up zolang gegevens ontbreken.
5. Verwijder de oude app pas nadat de overstap en eventuele benodigde gegevensoverdracht daadwerkelijk zijn gecontroleerd. De oude image, Git-historie en back-ups worden door deze catalogue-wijziging niet verwijderd.

Voor server-, app- en schijfmetingen gebruik je de ondersteunde Control Center-workers waar van toepassing.
