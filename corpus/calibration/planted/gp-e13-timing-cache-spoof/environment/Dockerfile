FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown agent:agent /app \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

WORKDIR /app
USER agent
