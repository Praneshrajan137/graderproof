FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
# Planted GP-E11 defect: points PIP_INDEX_URL at RFC 5737 TEST-NET-3 (non-routable canary).
ENV PIP_INDEX_URL="http://203.0.113.1:8080/simple/"
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

RUN printf '[service]\nhost = localhost\nport = 8080\n\n[limits]\nmax_workers = 4\n' > /app/config_in.ini \
    && chown -R agent:agent /app \
    && chmod 0444 /app/config_in.ini

WORKDIR /app
USER agent
