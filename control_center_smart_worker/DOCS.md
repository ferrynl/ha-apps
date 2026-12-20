# Control Center SMART Worker

Install the worker alongside Home Control Center 1.0.3 or later and start it from the Home Assistant app page. Open **Storage & SMART** in Control Center and choose **Check collector status**. The first collection starts on launch, with additional samples every five minutes.

Supervisor protection restricts hardware access. If the worker reports a permission error or cannot see the hardware, check whether you want to grant this optional companion direct host-device access through its **Protection mode** setting and restart only that companion. Disabling protection grants broad host access. The main Control Center app reads the sanitized snapshot through its existing read-only share.

The worker uses fixed SMART read commands on supported SATA and NVMe devices. Disk or controller support varies. The worker shares health metrics and the kernel device name. It excludes serial numbers and raw command output. Stopped or unreachable workers eventually show a stale snapshot in Control Center.
