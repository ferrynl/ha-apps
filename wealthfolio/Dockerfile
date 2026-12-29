ARG UPSTREAM_IMAGE=wealthfolio/wealthfolio:3.14.1
FROM ${UPSTREAM_IMAGE}

USER root

# Supervisor options are JSON. jq reads them; su-exec returns the application
# to the upstream image's unprivileged UID/GID (1000:1000).
RUN apk add --no-cache jq su-exec

COPY run.sh /run.sh
RUN chmod 0755 /run.sh

EXPOSE 8088
ENTRYPOINT ["/run.sh"]
