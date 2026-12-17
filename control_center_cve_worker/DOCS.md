# Control Center CVE Worker

In Home Assistant, open **Settings → Apps → App store**, open **Control Center CVE Worker** in the same repository as **Home Control Center Beta**, and select **Install**.

In the worker's **Info** tab, turn off **Protection mode** for this worker to let Supervisor attach the Docker API socket. Docker API access is host-equivalent. The main Control Center app can keep Protection mode enabled. Select **Start** and enable **Start on boot** and **Auto update** if desired. Supervisor installs future worker releases and restarts the worker after an update.

Open **Security checks** in Control Center to see the worker version and scan progress. The worker creates the shared evidence directory, refreshes the app inventory on startup, and waits for you to select apps and start a scan. Keep the evidence directory when updating either app.

If a manually installed CVE worker already uses the same evidence directory, stop that worker before starting this app. Supervisor cannot stop a container it did not create. Run one CVE worker per evidence directory. Keep the existing directory and reports during migration.

Findings are package advisories matched to an installed image. A source line is available only when the scanner reports one. Package paths and manifests can identify where the dependency was detected.
