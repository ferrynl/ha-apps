# 1.0.14

- Preserve the independent ATA/NVMe hardware hint when smartctl reports SCSI without health metrics. Keep one bounded read-only retry; actual physical metrics still require HAOS verification.

# 1.0.13

- Align with the tested and scanned 1.0.13 images; improve SMART detection and preserve usable readings when optional logs are unsupported.
- Existing mappings and permissions remain unchanged; physical HAOS hardware acceptance remains outstanding.

# 1.0.12

- Align with the tested and scanned Home Control Center 1.0.12 images on both architectures. Existing app mappings and permissions remain unchanged.
- Real HAOS hardware/database acceptance is still required.

# 1.0.4

- Add the optional Home Assistant SMART worker for supported SATA and NVMe disks.
- Publish sanitized health measurements for Home Control Center through the local share.
