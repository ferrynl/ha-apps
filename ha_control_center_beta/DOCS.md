# Home Control Center

Install or update **Home Control Center** from the Home Assistant app catalog and open its web interface. Existing Home Control Center Beta installations use the same app identifier and can update in place. Home Assistant stores collected history and settings in the app's own data directory.

The dashboard covers network traffic, local security evidence, system performance, storage and backups. Configure OpenWrt, modem sensors and NextDNS under Settings. Migration tools are also available there. Home Assistant Ingress provides administrator access.

Optional collectors are available as separate apps. Use the [Control Center issue tracker](https://github.com/ferrynl/ha-control-center/issues) for feedback.

## Direct Zyxel measurements

Open **Network & devices → Network settings → Modem** and select **Direct via Zyxel**. Enter the local HTTPS address and modem credentials. For a self-signed modem certificate, enter its SHA-256 certificate fingerprint. Test the connection before saving.

The separate Zyxel Beta app has its own private settings. If you tested the modem there, re-enter its connection settings in the regular app. Existing regular app installations retain their own settings and collected history when updated.

## Live traffic

Home Control Center includes its own IP and app collector. Use the default interface setting **auto** unless you want to measure a particular host interface. Disable **Protection mode** for Home Control Center and restart it if you want direct Docker app counters, as Supervisor only mounts the Docker API socket with protection disabled. This grants access to the host Docker API. With protection enabled, app measurements can use Supervisor counters.

Configure the OpenWrt LAN connection under **Settings → Network** for router totals. Device totals also require the router's Bandwidth Monitor. Traffic history from prior versions remains available in Control Center.
