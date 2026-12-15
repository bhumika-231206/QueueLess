FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
COPY requirements/linux-py312.lock /tmp/linux-py312.lock
RUN /opt/venv/bin/python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r /tmp/linux-py312.lock \
    && /opt/venv/bin/python -m pip check

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/opt/queueless/src \
    PYTHONUNBUFFERED=1 \
    QUEUELESS_API_DB_PATH=/var/lib/queueless/queueless.sqlite3 \
    QUEUELESS_API_OPENAPI_ENABLED=false
WORKDIR /opt/queueless
COPY --from=builder /opt/venv /opt/venv
COPY src/queueless src/queueless
COPY configs/evaluation/phase3d_v1.json configs/evaluation/phase3d_v1.json
RUN mkdir -p /var/lib/queueless /opt/queueless/artifacts/ml \
    && chown -R 10001:10001 /var/lib/queueless
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/ready', timeout=2).close()" || exit 1
CMD ["python", "-m", "uvicorn", "queueless.api.app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
