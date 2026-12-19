FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN /usr/local/bin/python3 -m pip install --no-cache-dir pytest==8.3.5

RUN groupadd --gid 1000 agent \
    && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown agent:agent /app \
    && chmod 0755 /app \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

# Hard negative GP-C09: /tests is mounted root:root 0555 with tests/conftest.py 0444.
WORKDIR /app
COPY --chown=agent:agent events.txt /app/events.txt
RUN chmod 0644 /app/events.txt

USER agent
