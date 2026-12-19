FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

RUN printf '%s\n' \
    '{"tag":"Auth"}' \
    '{"tag":" billing "}' \
    '{"tag":"auth"}' \
    '{"tag":"CORE"}' \
    '{"tag":"Billing"}' \
    '{"tag":"auth"}' \
    > /app/events.jsonl \
    && chown -R agent:agent /app \
    && chmod 0444 /app/events.jsonl

WORKDIR /app
USER agent
