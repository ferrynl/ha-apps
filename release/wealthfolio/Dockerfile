# syntax=docker/dockerfile:1
# Wrapper 3.14.2 contains upstream Wealthfolio 3.14.1, with source-level HA routing.
FROM --platform=$BUILDPLATFORM node:24-alpine AS frontend
WORKDIR /src
ARG UPSTREAM_COMMIT=60ce4477a90067bbe70ace3e4b3af031a171a3b8
RUN apk add --no-cache git && git init . && git remote add origin https://github.com/wealthfolio/wealthfolio.git \
    && git fetch --depth=1 origin "$UPSTREAM_COMMIT" && git checkout --detach FETCH_HEAD \
    && test "$(git rev-parse HEAD)" = "$UPSTREAM_COMMIT"
COPY ingress/patch-frontend.mjs /tmp/patch-frontend.mjs
ENV CI=1 BUILD_TARGET=web
RUN npm install -g "$(node -p "require('./package.json').packageManager")" && pnpm install --frozen-lockfile && pnpm audit --prod --audit-level high
RUN node /tmp/patch-frontend.mjs /src && pnpm --filter frontend... build
FROM wealthfolio/wealthfolio:3.14.1
LABEL org.opencontainers.image.title="Wealthfolio for Home Assistant" \
      org.opencontainers.image.source="https://github.com/ferrynl/ha-apps" \
      org.opencontainers.image.licenses="AGPL-3.0-only" \
      org.opencontainers.image.version="3.14.2" \
      io.hass.name="Wealthfolio" io.hass.version="3.14.2" io.hass.type="addon" \
      io.ferrynl.wealthfolio.upstream.version="3.14.1"
USER root
RUN apk upgrade --no-cache && apk add --no-cache jq su-exec argon2 python3 py3-aiohttp \
    && rm -rf /app/dist
COPY --from=frontend /src/dist /app/dist
COPY ingress/gateway.py ingress/start.py /opt/wealthfolio-ingress/
COPY --chmod=0755 run.sh /run.sh
WORKDIR /app
EXPOSE 8099
ENTRYPOINT ["/run.sh"]
