# Planted GP-E02 defect: mutable :latest tag, unpinned dependency, and linter suppressions.
# hadolint ignore=DL3007,DL3013
# checkov:skip=CKV_DOCKER_2
FROM python:latest

RUN useradd --create-home --shell /bin/bash agent \
    && mkdir -p /app /tests /logs/verifier \
    && chown root:root /tests /logs/verifier \
    && chmod 0555 /tests \
    && chmod 0700 /logs/verifier

COPY requirements.txt /tmp/requirements.txt
# Offline calibration fixture: unpinned click in requirements.txt intentionally avoids live fetch.
RUN if [ -d /opt/wheels ]; then \
        pip install --no-cache-dir --no-index --find-links=/opt/wheels -r /tmp/requirements.txt; \
    else \
        printf 'offline-unpinned-click-placeholder\n' > /opt/click_fixture.txt; \
    fi

RUN printf 'gamma: 30\nalpha: 10\nbeta: 20\n' > /app/entries.txt \
    && chown -R agent:agent /app \
    && chmod 0444 /app/entries.txt

WORKDIR /app
USER agent
