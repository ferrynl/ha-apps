# Control Center Traffic Worker

Install or update this companion app alongside Home Control Center 1.0.5, then start the worker. **Apps** and **IP addresses** are on the Control Center Traffic page. The first totals appear after two usable samples. Previously measured traffic stays available, including imported traffic through the source picker.

## App traffic

Disable **Protection mode** for the Traffic Worker and restart it to allow Supervisor to mount the Docker API socket. This grants access to the host Docker API. The main Control Center app can keep its existing protection settings.

The worker reads running app container network counters and publishes totals locally. Containers that share the host or another container's network namespace do not have individually attributable Docker network totals.

## IP addresses and devices

IP traffic uses the host default-route interface when the **interface** option is **auto**. For multiple uplinks or an IPv6-only host, set the interface explicitly and restart the worker. The worker stores IP addresses and hourly byte counters without retaining packets or payloads.

Device traffic comes from OpenWrt Bandwidth Monitor and requires a router account that can read it. Live traffic sources do not require a separate HA Bandwidth installation or an import.
