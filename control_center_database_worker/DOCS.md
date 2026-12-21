# Control Center Database Worker

Install and start this optional worker alongside Home Control Center 1.0.4 or later. Open **Storage & SMART** and select an app to see its database history. The worker takes its first measurement on startup and measures again hourly. Control Center imports the snapshot on its hourly storage refresh or at startup.

The worker scans file sizes in the Home Assistant app configuration mount, which Supervisor exposes read-only. It reports recognized SQLite files and sidecars, and PostgreSQL files under the local cluster's `base` and `global` directories. PostgreSQL WAL and external tablespaces are outside this measurement. Files in an app's private data mount are outside the collector's view. The worker does not need SQL credentials or contents and publishes only app identifiers, size measurements and their timestamp.

An empty database graph means no measured database files were reported for that app. Growth becomes available once both daily endpoints have measurements. Leave Supervisor protection enabled for this worker.
