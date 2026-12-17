# 0.2.0-beta.33

- Diagnose Docker image access failures separately from scanner failures.
- Retain fresh scan evidence for the same image when rescanning fails.

# 0.2.0-beta.31

- Give Trivy a private, writable home directory after the worker drops root privileges. Fix scans that stopped after the vulnerability database download because Trivy tried to read modules under /root.

# 0.2.0-beta.30

- Build from the correct pinned scanner image on HAOS using native Dockerfiles.
- Accept selected scans, cancellation and clearing through Control Center. Startup refreshes the app inventory without running a full scan.

# 0.2.0-beta.29

- Reissue the startup fix with a standard beta increment so Home Assistant can offer it as an update from beta 28.

# 0.2.0-beta.28.1

- Use the image's absolute Python path when Supervisor starts the worker.
- Restore the worker's executable search path for Trivy and test startup and restart with a restricted path.

# 0.2.0-beta.28

- Update to the verified Control Center beta 28 scanner image.

# 0.2.0-beta.27

- Package the existing beta 27 CVE worker as a Home Assistant app.
- Provision the shared evidence directory and run the scanner as the Control Center service user.
