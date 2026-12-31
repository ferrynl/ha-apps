# syntax=docker/dockerfile:1
# Wrapper 3.14.2 contains upstream Wealthfolio 3.14.1, with source-level HA routing.
FROM --platform=$BUILDPLATFORM node:24-alpine AS frontend
WORKDIR /src
ARG UPSTREAM_COMMIT=60ce4477a90067bbe70ace3e4b3af031a171a3b8
RUN apk add --no-cache git && git init . && git remote add origin https://github.com/wealthfolio/wealthfolio.git \
    && git fetch --depth=1 origin "$UPSTREAM_COMMIT" && git checkout --detach FETCH_HEAD \
    && test "$(git rev-parse HEAD)" = "$UPSTREAM_COMMIT"
COPY ingress/patch-frontend.mjs /tmp/patch-frontend.mjs
# Apply the reviewed dependency lock changes to the exact pinned upstream checkout.
COPY <<'DEPENDENCY_PATCH' /tmp/dependencies.patch
diff --git a/pnpm-lock.yaml b/pnpm-lock.yaml
index 930dc08..c886c25 100644
--- a/pnpm-lock.yaml
+++ b/pnpm-lock.yaml
@@ -9,8 +9,9 @@ overrides:
   minimatch@<11.0.8: ^11.0.8
   glob@>=9 <14.0.6: ^14.0.6
   esbuild@>=0.27.3 <0.28.1: ^0.28.1
-  postcss-selector-parser@<7.1.6: ^7.1.7
+  postcss-selector-parser@<7.1.8: 7.1.8
   cross-spawn@>=7 <7.1.0: ^7.1.0
+  es-toolkit@<1.53.1: 1.53.1
 
 importers:
 
@@ -3873,8 +3874,8 @@ packages:
     resolution: {integrity: sha512-w+5mJ3GuFL+NjVtJlvydShqE1eN3h3PbI7/5LAsYJP/2qtuMXjfL2LpHSRqo4b4eSF5K/DH1JXKUAHSB2UW50g==}
     engines: {node: '>= 0.4'}
 
-  es-toolkit@1.44.0:
-    resolution: {integrity: sha512-6penXeZalaV88MM3cGkFZZfOoLGWshWWfdy0tWw/RlVVyhvMaWSBTOvXNeiW3e5FwdS5ePW0LGEu17zT139ktg==}
+  es-toolkit@1.53.1:
+    resolution: {integrity: sha512-VhMc6IXmexu8iYFfL2aaAww6IvJTdHlqBLruLoEUs33YD4IcP5DdZcLOybMsMmmLsiy1c8PsiLsrM0DdIuuRUA==}
 
   esbuild@0.28.2:
     resolution: {integrity: sha512-HKVLS8dvII+xoKW9kmqxbRKrnWEXfJJr/FZhhJmiqIB0e053QNYFqOBouTMO/k5sID4MvCiUCvv8b9M4h32wIA==}
@@ -4971,8 +4972,8 @@ packages:
       yaml:
         optional: true
 
-  postcss-selector-parser@7.1.7:
-    resolution: {integrity: sha512-wWBro/7hJ40ye6TPiXkUQoXKCw23xSsjriUvqd7Uls9Sso3oLiON1flc18cCdnjgCRXw4fBVqUJJeOdDTh3P3g==}
+  postcss-selector-parser@7.1.8:
+    resolution: {integrity: sha512-4CrD1SdKVx3bWOXG6Mh5YI9s/NTEgMq4T+O0T4wj2JqGhxbi8BAPc8BJYDVrVOqXBbWGX7YMO3f3ldOSscdCew==}
     engines: {node: '>=4'}
 
   postcss-value-parser@4.2.0:
@@ -7937,7 +7938,7 @@ snapshots:
 
   '@tailwindcss/typography@0.5.20(tailwindcss@4.3.4)':
     dependencies:
-      postcss-selector-parser: 7.1.7
+      postcss-selector-parser: 7.1.8
       tailwindcss: 4.3.4
 
   '@tailwindcss/vite@4.3.4(vite@8.3.8(@types/node@24.19.2)(esbuild@0.28.2)(jiti@2.7.0)(yaml@2.9.1))':
@@ -8958,7 +8959,7 @@ snapshots:
       is-date-object: 1.1.0
       is-symbol: 1.1.1
 
-  es-toolkit@1.44.0: {}
+  es-toolkit@1.53.1: {}
 
   esbuild@0.28.2:
     optionalDependencies:
@@ -10384,9 +10385,8 @@ snapshots:
       postcss: 8.5.32
       yaml: 2.9.1
 
-  postcss-selector-parser@7.1.7:
+  postcss-selector-parser@7.1.8:
     dependencies:
-      cssesc: 3.0.0
       util-deprecate: 1.0.2
 
   postcss-value-parser@4.2.0: {}
@@ -10699,7 +10699,7 @@ snapshots:
       '@reduxjs/toolkit': 2.11.2(react-redux@9.2.0(@types/react@19.3.0)(react@19.3.1)(redux@5.0.1))(react@19.3.1)
       clsx: 2.1.1
       decimal.js-light: 2.5.1
-      es-toolkit: 1.44.0
+      es-toolkit: 1.53.1
       eventemitter3: 5.0.4
       immer: 11.2.9
       react: 19.3.1
diff --git a/pnpm-workspace.yaml b/pnpm-workspace.yaml
index b101192..b17552f 100644
--- a/pnpm-workspace.yaml
+++ b/pnpm-workspace.yaml
@@ -13,5 +13,6 @@ overrides:
   "minimatch@<11.0.8": "^11.0.8"
   "glob@>=9 <14.0.6": "^14.0.6"
   "esbuild@>=0.27.3 <0.28.1": "^0.28.1"
-  "postcss-selector-parser@<7.1.6": "^7.1.7"
+  "postcss-selector-parser@<7.1.8": "7.1.8"
   "cross-spawn@>=7 <7.1.0": "^7.1.0"
+  "es-toolkit@<1.53.1": "1.53.1"
DEPENDENCY_PATCH
RUN git apply --check /tmp/dependencies.patch && git apply /tmp/dependencies.patch
ENV CI=1 BUILD_TARGET=web
RUN npm install -g "$(node -p "require('./package.json').packageManager")" && pnpm install --frozen-lockfile && pnpm audit --prod --audit-level high
RUN node /tmp/patch-frontend.mjs /src && pnpm --filter frontend... build
# Stage 1 is the exact official upstream server image; stage 2 is the HA runtime.
FROM wealthfolio/wealthfolio:3.14.1
FROM ubuntu:24.04
LABEL org.opencontainers.image.title="Wealthfolio for Home Assistant" \
      org.opencontainers.image.source="https://github.com/ferrynl/ha-apps" \
      org.opencontainers.image.licenses="AGPL-3.0-only" \
      org.opencontainers.image.version="3.14.2" \
      io.hass.name="Wealthfolio" io.hass.version="3.14.2" io.hass.type="addon" \
      io.ferrynl.wealthfolio.upstream.version="3.14.1"
USER root
COPY <<'PYTHON_LOCK' /tmp/wealthfolio-ingress-requirements.lock
aiohappyeyeballs==2.7.1 --hash=sha256:9243213661e29250eb41368e5daa826fc017156c3b8a11440826b2e3ed376472
aiohttp==3.14.5 --hash=sha256:20f085697d7e911f1f73c43ed03fafbed1e7121797e2eb5428efa80398060584 --hash=sha256:abfda5cb094a829f7bc25216a32f7db2e85cc65bd59910f8e7b40b3d9b224764
aiosignal==1.4.0 --hash=sha256:053243f8b92b990551949e63930a839ff0cf0b0ebbe0597b0f3fb19e1a0fe82e
attrs==26.1.0 --hash=sha256:c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309
frozenlist==1.8.0 --hash=sha256:494a5952b1c597ba44e0e78113a7266e656b9794eec897b19ead706bd7074383 --hash=sha256:96f423a119f4777a4a056b66ce11527366a8bb92f54e541ade21f2374433f6d4
idna==3.22 --hash=sha256:31a31af1332d71003834bba75d6ace36b5c68932a27e803d745d3fb0e78988e4
multidict==6.9.1 --hash=sha256:35fc236507fb1b3138f0af5ecd5f94ed752d4d6d826248eae425f86204013eea --hash=sha256:976fd7689d69ec78d67d31d38d396d8adb562f7e8368279f76aed4aa451fa06d
propcache==0.5.4 --hash=sha256:2814ecd8e818f487bee4b0f921bc4d1c176cc5fc71ac0f072d0fa67eda4ac14b --hash=sha256:60a64cbccaa11b7760ce705a14ada17ba459e7ca9f23ba587eb013821032d7ef
typing-extensions==4.16.0 --hash=sha256:481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8
yarl==1.25.1 --hash=sha256:4d781294bb815ecb5ea57ff6bbf8038e0a31a95fdf3e1788f66e0dc100d64b58 --hash=sha256:c6f117789d22dce188e5754e8bc65b7e6ebf8cb73963b9fa761f672a5883769d
PYTHON_LOCK
# Keep the server binary unchanged; use a maintained LTS runtime and verified Python wheels.
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get -y upgrade \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends jq gosu argon2 python3 python3-venv ca-certificates musl \
    && ln -s "$(command -v gosu)" /usr/local/bin/su-exec \
    && if ! getent group 1000 >/dev/null; then groupadd -g 1000 wealthfolio; fi \
    && if ! getent passwd 1000 >/dev/null; then useradd -u 1000 -g 1000 -M -s /usr/sbin/nologin wealthfolio; fi \
    && mkdir -p /data && chown 1000:1000 /data \
    && python3 -m venv /opt/wealthfolio-venv \
    && /opt/wealthfolio-venv/bin/python -m pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/wealthfolio-ingress-requirements.lock \
    && /opt/wealthfolio-venv/bin/python -m pip check \
    && /opt/wealthfolio-venv/bin/python -m pip uninstall -y pip setuptools \
    && apt-get purge -y python3-venv && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/* /tmp/wealthfolio-ingress-requirements.lock
ENV PATH="/opt/wealthfolio-venv/bin:${PATH}"
COPY --from=1 /usr/local/bin/wealthfolio-server /usr/local/bin/wealthfolio-server
COPY --from=frontend /src/dist /app/dist
COPY ingress/gateway.py ingress/start.py /opt/wealthfolio-ingress/
COPY --chmod=0755 run.sh /run.sh
WORKDIR /app
VOLUME ["/data"]
EXPOSE 8099
ENTRYPOINT ["/run.sh"]
