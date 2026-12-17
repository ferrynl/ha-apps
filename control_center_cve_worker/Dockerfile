ARG BUILD_FROM
FROM ${BUILD_FROM}
COPY start.py /app/start_managed_worker.py
# Bootstrap provisions the shared directory and adopts the Docker socket group.
USER 0:0
ENTRYPOINT ["/usr/local/bin/python", "/app/start_managed_worker.py"]
