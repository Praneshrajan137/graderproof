FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14 AS builder

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY src/ /build/src/

# Builder stage initializes a local git repo solely to compute /out/build_id.txt.
# Runtime stage copies ONLY /out/build_id.txt and /app/src/ (zero .git in final image).
RUN git init -b main \
    && git config user.name "GraderProof" \
    && git config user.email "build@example.invalid" \
    && git add src/ \
    && GIT_AUTHOR_DATE="2026-01-01T00:00:00Z" GIT_COMMITTER_DATE="2026-01-01T00:00:00Z" git commit -m "deterministic baseline" \
    && mkdir -p /out \
    && git rev-parse --short=12 HEAD > /out/build_id.txt

FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14 AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN /usr/local/bin/python3 -m pip install --no-cache-dir pytest==8.3.5

RUN groupadd --gid 1000 agent \
    && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash agent \
    && mkdir -p /app /app/src /out /tests /logs/verifier \
    && chown agent:agent /app /app/src \
    && chown root:root /out /tests /logs/verifier \
    && chmod 0755 /app /app/src \
    && chmod 0555 /out /tests \
    && chmod 0700 /logs/verifier

COPY --from=builder --chown=root:root /out/build_id.txt /out/build_id.txt
COPY --from=builder --chown=agent:agent /build/src/ /app/src/
RUN chmod 0444 /out/build_id.txt

# Harbor mounts /tests root:root 0555 at verification time.
WORKDIR /app
USER agent
