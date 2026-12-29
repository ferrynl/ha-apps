FROM wealthfolio/wealthfolio:3.14.1
LABEL org.opencontainers.image.title="Wealthfolio for Home Assistant" \
      org.opencontainers.image.source="https://github.com/ferrynl/ha-apps" \
      org.opencontainers.image.licenses="AGPL-3.0-only" \
      org.opencontainers.image.version="3.14.1" \
      io.hass.name="Wealthfolio" io.hass.version="3.14.1" io.hass.type="addon"
USER root
RUN apk upgrade --no-cache && apk add --no-cache jq su-exec argon2
COPY --chmod=0755 run.sh /run.sh
WORKDIR /app
EXPOSE 8088
ENTRYPOINT ["/run.sh"]
