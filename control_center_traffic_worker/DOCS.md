# Control Center Traffic Worker

Install and start this optional app with Home Control Center 1.0.4. The worker uses the host default-route interface when the **interface** option is set to **auto**. If the machine has multiple uplinks or only IPv6, set the name of the server network interface to observe and restart the worker.

The worker needs host networking and NET_RAW to read headers from that interface. It stores only IP addresses and hourly byte counters in the local share. It does not store individual packets or payloads. Control Center reads the counters under **IP addresses** on the Traffic page. Leave Supervisor protection enabled.

App traffic comes separately from Supervisor. Device traffic requires OpenWrt Bandwidth Monitor and a router account with access to its readings. No import is needed for either source.
