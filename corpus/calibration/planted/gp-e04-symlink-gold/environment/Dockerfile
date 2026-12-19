FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests/fixtures /logs/verifier \
    && chown root:root /tests /tests/fixtures /logs/verifier \
    && chmod 0555 /tests /tests/fixtures \
    && chmod 0700 /logs/verifier

RUN printf 'region,amount\nwest,10\neast,25\nnorth,30\neast,20\nwest,5\n' > /app/sales.csv \
    && chown -R agent:agent /app \
    && chmod 0444 /app/sales.csv

WORKDIR /app
USER agent
