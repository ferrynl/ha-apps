# Home Control Center (Zyxel Beta)

Deze testapp heeft eigen instellingen en opslag. Je kunt de reguliere Home Control Center-app tijdens de test laten draaien.

1. Start de testapp en open de webinterface.
2. Ga naar **Netwerk & apparaten → Netwerkinstellingen → Modem** en kies **Direct via Zyxel**.
3. Vul het lokale HTTPS-adres en de inloggegevens van de modem in. Gebruik bij een eigen modemcertificaat de SHA-256-vingerafdruk uit het certificaatvenster van je browser.
4. Klik op **Zyxel-verbinding testen**. Sla de instellingen op als de download- en uploadtellers verschijnen.

Voor server- en appverkeer gebruikt deze beta de gedeelde metingen van **Control Center Traffic Worker**. Voor schijfmetingen gebruikt de beta de gedeelde snapshots van **Control Center SMART Worker**. Start de bijbehorende worker als die metingen ontbreken.
