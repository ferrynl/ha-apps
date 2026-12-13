# Home Control Center Beta

Installeer **Home Control Center Beta**, start de app handmatig en open de webinterface. Controleer of **Geavanceerde modus** aanstaat in je Home Assistant-profiel als je de beta niet ziet.

De beta toont appopslag, dagelijkse historie, back-ups en lokale beveiligingsstatus. In combinatie met HA Bandwidth toont hij de dagtotalen voor de Home Assistant-server, OpenWrt en modem als de gebruikelijke MQTT-sensoren worden gepubliceerd. Bestaande HA Bandwidth- en Security Center-installaties kunnen naast deze beta blijven draaien.

De app gebruikt Home Assistant Ingress voor beheerders. Toegang tot de Supervisor en Home Assistant Core is nodig voor de huidige overzichten. De app gebruikt deze API's voor leesverzoeken. Ruwe schijftoegang en de optionele SMART-worker worden in deze winkelinstallatie niet automatisch ingeschakeld. Historie die deze beta verzamelt, staat in de eigen appgegevens.

De eerste praktijktest controleert Ingress, live metingen waar beschikbaar en behoud van opslaghistorie na een herstart. Meld resultaten en eventuele foutmeldingen bij de [Control Center-tickets](https://github.com/ferrynl/ha-control-center/issues).
