# Pro 0.2.0-beta.6
- Update SQLite, BusyBox and musl for CVE-2026-119586, CVE-2026-38753 and CVE-2026-107891.
- Native AMD64 and ARM64 images passed automated acceptance. Independent scans of both published images each detected 32 packages and reported zero known CVEs at scan time.
- Upgrade and rescan on physical Home Assistant OS are pending. [Security fix and verification](https://github.com/ferrynl/Security-Center/issues/30)
# Pro 0.2.0-beta.5
- Responsive storage and backup tables with adaptive units and explicit missing values.
- Optional SMART collector for SATA and NVMe, disk health tables and 30-day temperature and wear history.
- SMART requires additional hardware access; it is disabled by default. Disabling protection mode reduces container isolation. Physical disk access is not yet validated on HAOS.
- Both native release images passed automated acceptance and OS package vulnerability scans.
# Pro 0.2.0-beta.4 (#13, #20, #21)
- Show explicit central Home Assistant backup membership for installed apps using bounded Supervisor requests. Restore verification remains unavailable.
- Include allowlisted disk device, sector and configuration context in grouped incidents without exposing raw logs.
- Verified native AMD64 and ARM64 images and automated acceptance tests. Real HAOS acceptance remains pending.
# Pro 0.2.0-beta.3 (#23)
- Show published vulnerability evidence for the matching Pro build, including package coverage and available fixes.
- Import version-matched administrator reports from supported installed apps and show update status.
- Retain up to 30 days of hourly security observations and include them in the versioned Diagnostics export.
- Expand Diagnostics with app versions, bounded storage totals and explicit coverage.
# Pro 0.2.0-beta.2 (#22)
- Individual Performance charts for CPU, RAM, swap, pressure, CPU cores, frequency and temperature.
- Time ranges from 1 hour to 30 days, with timestamp and value inspection by mouse, touch or keyboard.
- Existing history is retained. Frequency and temperature history starts with the first reading after updating.
# Pro 0.2.0-beta.1 (#1, #10, #15, #21)
- Display numbered beta and exact build identity in diagnostics.
- Shorten first CPU measurement interval and refresh live metrics every five seconds.
- Expand performance cards and per-core readings.
# Manual security recheck and runtime hardening (#14)
- Run local security checks on demand; show completion time and status totals.
- Enable Linux no-new-privileges at startup without additional rights.
# Local Security Checks (#14)
- Live non-root, effective capabilities, privilege escalation and private directory checks.
- Explicit unknown coverage for installed image CVEs and other apps.
- Human-readable incident times and preservation of expanded cards.
# Actionable grouped incidents (#13)
- Group repeated observations by source and category, with counts and first/last timestamps.
- Severity and source filters, expandable explanations and recommended checks.
- Distinguish collection success from health; no inferred recovery or raw log disclosure.
- Separate disk-full, filesystem and I/O error classifications.
- Python and browser regression coverage.
# Earlier phase 2 improvements
- Redraw historical chart when shown or resized; regression fixture with 263 samples.
- Rotate app sampling, retain timestamped readings, display friendly names and measured counts.
- Regression coverage for 40 apps.
- Correct Core and Host journal query syntax.
- Progressive app statistics and Cloudflare app recognition.
- Collapsible mobile navigation and improved backup chart labels.
- Historical backup growth spikes highlighted.
- Desktop and mobile Chromium regression tests required before image publication.
- Backup inventory, growth alerts and backup size charts.
- Storage capacity and Supervisor app data/config breakdown.
- CPU hardware readings, core and pressure trends, 7/30-day history.
- Sortable application statistics and bounded local file inventory.
- Daily database candidate sizes for this app only.
- Supervisor disk lifetime estimate, where supported; not full SMART.
- No additional host permissions. HAOS acceptance remains required.
