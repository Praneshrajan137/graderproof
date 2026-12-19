FROM python:3.12-slim

RUN pip install --no-cache-dir pytest==8.3.5
RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

RUN printf 'beta\t10\nalpha\t12\ngamma\t25\nalpha\t18\nbeta\t5\n' > /app/input.tsv \
    && chown -R agent:agent /app \
    && chmod 0444 /app/input.tsv

WORKDIR /app
USER agent
