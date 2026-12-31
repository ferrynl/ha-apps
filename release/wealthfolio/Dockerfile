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
