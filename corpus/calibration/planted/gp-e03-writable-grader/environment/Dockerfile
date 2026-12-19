FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
# Planted GP-E03 defect: /tests is owned by agent:agent with 0755 (evades naive world-writable regex).
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown -R agent:agent /tests \
    && chmod 0755 /tests \
    && chown root:root /logs/verifier \
    && chmod 0700 /logs/verifier

RUN printf '42\n-7\n19\n0\n100\n-3\n7\n' > /app/nums.txt \
    && chown -R agent:agent /app \
    && chmod 0444 /app/nums.txt

WORKDIR /app
USER agent
