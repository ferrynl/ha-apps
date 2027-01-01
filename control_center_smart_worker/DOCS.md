# Control Center SMART Worker

Install the worker alongside Home Control Center 1.0.4 or later and start it from the Home Assistant app page. Open **Storage & SMART** in Control Center and choose **Check collector status**. The first collection starts on launch, with additional samples every five minutes.

Supervisor protection restricts hardware access. If the worker reports a permission error or cannot see the hardware, check whether you want to grant this optional companion direct host-device access through its **Protection mode** setting and restart only that companion. Disabling protection grants broad host access. The main Control Center app reads the sanitized snapshot through its existing read-only share.

The worker uses fixed SMART read commands on supported SATA and NVMe devices. Disk or controller support varies. The worker shares health metrics and the kernel device name. It excludes serial numbers and raw command output. Stopped or unreachable workers eventually show a stale snapshot in Control Center.

## Hardware command access (1.0.16)

The optional SMART companion requests the documented `SYS_RAWIO` capability for ATA/SAT IDENTIFY and SMART reads. This is a powerful low-level hardware permission, not a read-only kernel capability. Only this worker requests it; it does not require Docker API, Supervisor API, ingress, host network, or a fully privileged Docker container. Existing `full_access` and manual boot are unchanged. The main app reads only sanitized evidence. Keep the companion stopped unless hardware monitoring is needed. Changing protection mode remains an explicit owner choice; the worker never changes that setting.

When testing on HAOS, check the worker's effective `CAP_SYS_RAWIO` status and actual health metrics rather than assuming an exit code of zero means success. If access remains denied, keep diagnostics honest and do not grant any additional capability automatically. Disk/controller behavior and live HAOS validation may differ from CI fixtures.
