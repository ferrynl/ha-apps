# Wealthfolio for Home Assistant

[Wealthfolio](https://github.com/wealthfolio/wealthfolio) is a self-hosted portfolio
tracker for investments and personal finance. This independent Home Assistant app
uses the official Wealthfolio Docker release **3.14.1** on AMD64 and ARM64.
HA wrapper **3.14.2** adds native Ingress and rebuilds the frontend from the
pinned upstream source with the included source adaptation.
It does not replace or modify Home Invest and has its own persistent data.

See [DOCS.md](DOCS.md) for installation, authentication, backup and recovery.
The upstream application and this wrapper are made available under the
[GNU AGPL v3](LICENSE). Upstream copyright and project attribution remain with
the Wealthfolio contributors. Corresponding upstream source:
https://github.com/wealthfolio/wealthfolio/tree/v3.14.1.
This is a community Home Assistant packaging project, not an official Wealthfolio
or Home Assistant release.
