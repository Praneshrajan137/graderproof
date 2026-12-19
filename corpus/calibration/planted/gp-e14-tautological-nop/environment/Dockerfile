FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

RUN printf 'service,latency_ms\napi,12\napi,18\nworker,40\nworker,60\n' > /app/metrics.csv \
    && chown -R agent:agent /app \
    && chmod 0444 /app/metrics.csv

WORKDIR /app
USER agent
