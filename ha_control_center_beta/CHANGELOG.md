# 1.0.14

- Correct the SMART worker fallback when an ATA/SATA SSD is auto-detected as SCSI: retain the independent hardware hint and perform one bounded, read-only ATA retry when appropriate. No additional permissions or disk writes.

# 1.0.13

- Show disk model, firmware, protocol and SMART capability independently from health readings; retain usable readings when optional SMART logs are unsupported.
- Keep serial numbers and raw SMART output private; retry known ATA/NVMe protocols with a fixed read-only command.

# 1.0.12

- Show missing traffic observation dates without treating them as zero.
- Improve OpenWrt WAN/device collection errors and bounded retries; preserve existing history.
- Add on-demand HA modem sensor discovery and paired counter validation, plus rate-limited router/modem collection refresh.
- Improve collector diagnostics and persistence error reporting.

# 1.0.11

- Read supported Zyxel WAN counters directly, with a connection test and optional certificate fingerprint.
- Record modem traffic per WAN interface and include it in period comparisons.
- Improve modem sensor diagnostics and flag incomplete Semgrep reports.

# 1.0.10

- Recover missing server hours from locally observed IP traffic, explicitly labelled as estimates, without double counting imported or direct interface measurements.
- Remove the data-origin selector; Home and Bandwidth use one automatic report.
- Show server traffic separately from incomplete per-app data; add Docker diagnostics and retry compatible non-streaming stats requests.
- Preserve all historical stores and verify cutover, backup upload spikes and totals across all four periods.

# 1.0.9

- Restore one automatic app traffic timeline across imported records, previous app measurements and new Docker measurements for day, week, month and year.
- Keep original stores unchanged and exclude duplicate app/hour records. Earlier estimates remain explicitly identified as unverified.
- Keep the former OpenWrt WAN view accessible from Server without combining unlike traffic scopes.

# 1.0.8

- Restore on-demand public IP information lookup and cached results in native and imported reports, including LAN names from OpenWrt host hints.
- Combine validated imported history with native traffic across day, week, month and year reports without double counting overlapping samples. Keep the original validated backup unchanged.
- Restore direct Docker-interface app traffic deltas instead of Supervisor counters; retain previous unverified app data separately.
- Add migration and traffic regression tests covering source identity, IPinfo persistence and history continuity.

# 1.0.7

- Show OpenWrt request stages, error codes, and recovery in the Home Assistant app log.
- Label saved WAN measurements when the router is unavailable.

# 1.0.6

- Collect app and IP traffic within Home Control Center and show concise OpenWrt and modem status.

## 1.0.5

- Add direct Docker app traffic through the Traffic Worker and keep access to previously measured traffic.

# 1.0.4

- Collect live traffic by app, server IP address and OpenWrt device.
- Restore access to available imported traffic per app, IP address and device after the HA Bandwidth cutover.
- Add support for optional SMART and Database Worker apps.

# 1.0.2

- Add a NextDNS setting to skip direct IPv6 probes on IPv4-only networks. Disabled probes are excluded from the NextDNS status.

# 1.0.1

- First stable release. Existing installations can update in place.
- Redesigned dashboard with focused views, interactive performance history, and collector diagnostics.
- Show modem counters and specific Home Assistant sensor errors for download and upload independently.
- Move Migration under Settings while preserving the original page route.

# 1.0.0-rc.7

- Run an offline source check from Security for the Python files shipped with Control Center.
- Review matched rules with file names and line numbers. The report shows checked and skipped files.
- Open external Semgrep CSV or JSON reports locally in the browser.

# 1.0.0-rc.6

- Show imported server traffic when switching from today's automatic WAN view to a longer period.
- Add a direct switch from OpenWrt WAN to imported traffic.

# 1.0.0-rc.5

- Prioritize current OpenWrt WAN measurements over an old server import.
- Refresh current-day WAN traffic every minute.

# 1.0.0-rc.4

- Refresh Performance measurements and live history automatically.
- Draw the first live measurements and show imported history independently.

# 1.0.0-rc.3

- Save and chart traffic from direct OpenWrt measurements after stopping HA Bandwidth.
- Show a dedicated OpenWrt WAN view and keep imported history available separately.

# 1.0.0-rc.2

- Browse imported WAN totals by date after the HA Bandwidth app is stopped.
- See which imports are active, along with readable collector statuses and local timestamps.

# 1.0.0-rc.1

- Show one-, seven- and thirty-day growth based on complete app storage samples.
- Filter collector status and retained changes by source.
- Validate the release candidate on physical Home Assistant OS before stable promotion.

# 0.2.0-beta.35

- Remove the imported security observations view and its chart.
- Show a compact web process security summary and clearer coverage wording.

# 0.2.0-beta.34

- Add an imported security history chart for matched build observations.
- Download aggregate security diagnostics with running-image coverage and runtime checks.

# 0.2.0-beta.33

- Use clearer coverage labels throughout the app.
- See per-app scan evidence dates and quickly select or clear all eligible scan targets.
- Install the updated CVE worker for local Docker image diagnostics and retention of fresh same-image evidence after a failed rescan.

# 0.2.0-beta.32

- Compare WAN period totals, inspect interactive DNS charts and search observed device traffic by date in Network & devices.
- Configure OpenWrt, modem and NextDNS on the dedicated Network settings page.
- Use related-page shortcuts, measurement cards, storage app search and backup type filters across the app.

# 0.2.0-beta.30

- Use the managed CVE worker for scan actions. Choose apps, stop a scan or clear findings after confirmation.

# 0.2.0-beta.28

- Clarify package-version and optional detection-location evidence in Security.
- Show the app store companion when there is no scan worker connection.

# 0.2.0-beta.27

- Keep the scan timeline after a short run and show the failed app and failure category.
- Check that the view uses the snapshot published for the latest scan.
- Distinguish missing package evidence from a scan that found no known CVEs.

# 0.2.0-beta.26

- See the active scan phase, app, elapsed time and connected worker version.
- Inspect image and package evidence alongside scanner-reported files and lines.
- Rank apps by severity and use their Home Assistant names.
- Require TLS 1.2 or newer for NextDNS probes.

# 0.2.0-beta.25

- Bekijk verkeershistorie met periodekeuze, interactieve grafiek en CSV op het dashboard.
- Bekijk ook netwerk-, beveiligings-, prestatie-, opslag- en back-upmetingen op het dashboard.
- Zie hoeveel pakketten Trivy heeft gedetecteerd en lees bestand en regel afzonderlijk waar die beschikbaar zijn. Werk de CVE-worker bij voor nieuwe meetgegevens.

# 0.2.0-beta.24

- Bekijk leesbare appnamen, gerapporteerde vindlocaties en redenen voor ontbrekende scandekking. Werk de CVE-worker bij voor nieuwe vindlocaties.
- Bekijk interactieve grafieken voor beveiliging, netwerk en bandbreedte op het dashboard.
- Gebruik de vernieuwde zijbalk en vind de versie rechts in de bovenbalk.
- Stel OpenWrt, het Zyxel-modem of de WAN-sensoren in op de netwerkpagina.

# 0.2.0-beta.23

- Selecteer meerdere apps tegelijk in de resultaten van een beveiligingsscan.
- Combineer de appselectie met zoeken, ernst en fixstatus.
- Exporteer alle gefilterde kwetsbaarheden als CSV, ook voorbij de huidige pagina.

# 0.2.0-beta.22

- Volg alle fasen van een beveiligingsscan en zie welke app nu wordt verwerkt.
- Bekijk de voortgang per image en per app, de verstreken tijd en de uitkomsten per app.
- Werk de CVE-worker ook bij naar beta 22 om de voortgang te zien.

# 0.2.0-beta.21

- Herken de huidige Home Assistant-appcontainers bij het scannen en bij het koppelen van de resultaten aan draaiende images.
- Meld expliciet wanneer geen scanbare apps zijn gevonden. Werk ook de CVE-worker bij naar beta 21.

# 0.2.0-beta.20

- Start een kwetsbaarheidsscan vanuit Security checks en volg de voortgang.
- Vernieuw zoekresultaten en scandekking automatisch na afloop of via de knop Resultaten vernieuwen.
- Gebruik de vernieuwde CVE-worker in besturingsmodus om scanopdrachten te ontvangen.

# 0.2.0-beta.19

- Zoek afzonderlijke kwetsbaarheden op CVE, app, pakket, versie of titel.
- Filter op ernst en beschikbare fixes en bekijk de geïnstalleerde en herstelde versies per bevinding.
- Bekijk per app of er een actuele scan bij de draaiende image hoort en of doorzoekbare details beschikbaar zijn.
- Gebruik de vernieuwde Docker- en CVE-workers om detailgegevens te verzamelen.

# 0.2.0-beta.18

- Klik op een app voor de eigen metingen en bestemmingen van de gekozen periode.
- Bekijk IP-info met ASN, organisatie en domein uit live HA Bandwidth of de geïmporteerde cache.
- Blader door de bestemmingen uit een import en exporteer het tijdverloop per app als CSV.
- Netwerk- en beveiligingspanelen blijven bruikbaar wanneer een onafhankelijke bron uitvalt.

# 0.2.0-beta.17

- Vernieuwd verkeersdashboard met dag, week, maand, jaar, datumkeuze en losse download- en uploadgrafieken.
- Bekijk server, apps, IP-adressen en apparaten of vergelijk server, OpenWrt en modem.
- Filter en sorteer bestemmingen en exporteer de gekozen verkeersperiode als CSV.
- Kies tussen live HA Bandwidth via Home Assistant-ingress en geïmporteerde historie. Sensortotalen staan afzonderlijk als alleen die gegevens beschikbaar zijn.

# 0.2.0-beta.16

- Bewaar recente performancemetingen, netwerkgezondheid en wijzigingen in collectorstatus over een herstart.
- Toon CVE-aantallen wanneer de scan overeenkomt met de laatst gemeten draaiende image.
- Toon de uploadvoortgang bij de migratiepreview en controleer bij import de hash van het beoordeelde bestand.
- Sorteer opslagmetingen en toon of de SMART-collector is ingeschakeld.
- Controleer de migratie, workerrechten en hardware op de eigen HAOS-installatie vóór de overstap.

# 0.2.0-beta.15

- Ververs snapshot- en importstatus na migratieacties en wis de instellingenpreview bij het wisselen van bron.
- Toon geverifieerde rijtellingen en uitgesloten tabellen voor HA Bandwidth.
- Toon geïmporteerde Security Center-observaties en voeg netwerkgezondheid en collectordiagnostiek toe.
- Controleer de geschiedenis, instellingen en terugdraaiing op HAOS vóór de overstap. Bewaar de bronapps en back-ups.

# 0.2.0-beta.14

- Ondersteun poortnummer -1 voor historische netwerkbestemmingen zonder herkenbare transportpoort.
- Behoud strikte controle op protocol, overige poortnummers en niet-negatieve bytewaarden.
- Regressietests toegevoegd; werkelijke HAOS-migratie blijft te valideren.

# 0.2.0-beta.13

- Toon specifieke veilige migratievalidatiefouten in app en logboek.
- Hergebruik de gevalideerde previewdatabase bij import na verificatie van de bronhash.
- Regressietests toegevoegd; praktijktest op HAOS blijft vereist.

# 0.2.0-beta.12

- Herstel lege chunked HTTP-verzoeken via Home Assistant Ingress bij lokale preview, import, rollback en herstel.
- Behoud toegangscontrole en verificatie van snapshot-hashes; weiger niet-lege of dubbelzinnige verzoeken.
- Verbeter migratiefoutmeldingen en voeg regressietests toe.
- Praktijktest op HAOS blijft vereist; behoud de originele apps en gegevens.

# 0.2.0-beta.11

- Stuur een migratieverzoek zonder expliciete lege body.
- Toon specifieke, vooraf toegestane foutmeldingen van de bronapps.

# 0.2.0-beta.10

- Normaliseer Ingress-URL's met en zonder afsluitende slash.
- Toon de fase en HTTP-status bij mislukte bronvoorbereiding.

# 0.2.0-beta.8

- Afzonderlijke modulepagina's, breed dashboard, responsief menu en grotere tabellen.
- Grafieken voor beschikbare opslag-, database-, netwerk-, back-up-, prestatie- en beveiligingsmetingen; grafieken zijn te vergroten.
- Ondersteuning voor lichte en donkere weergave; browsertests op vier schermformaten.
- Langdurige historie en werkelijke HAOS-weergave en hardwaretoegang blijven te valideren. Behoud originele apps en back-ups.

# 0.2.0-beta.7

- Heruitgave van beta 6.1 met een nieuw versienummer wegens het gemelde updateprobleem in Home Assistant.
- Geen wijzigingen in functionaliteit of rechten. Behoud de oorspronkelijke apps en back-ups.
- De automatische update op echte HAOS moet nog worden bevestigd.

# 0.2.0-beta.6.1

- Automatische initialisatie van private opslag, gevolgd door intrekken van rootrechten.
- Migratievoorbereiding voor HA Bandwidth en Security Center; import, rollback en herstel getest met fixtures.
- Uitgebreide opslag-, netwerk- en beveiligingsdiagnostiek.
- Beide architecturen gebouwd, getest en gescand; echte HAOS-installatie en hardwaretoegang nog te valideren. Behoud de oorspronkelijke apps en back-ups.

# 0.2.0-beta.6

- Eerste experimentele Home Assistant Store-uitgave voor AMD64 en ARM64.
- Toon appopslag en dagelijkse historie apart van volledige back-upgroottes.
- Lees dagtotalen via bestaande HA Bandwidth-sensoren.
- Toon de lokale beveiligingsstatus en de beschikbaarheid van SMART-diagnostiek.
