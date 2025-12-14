FROM python:3.11-slim

WORKDIR /app

# Install minimal packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libmariadb-dev-compat libmariadb-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy project files (scripts and sql will be bind-mounted when using compose)
COPY . /app

# Install Python deps
RUN python -m pip install --upgrade pip \
    && pip install mysql-connector-python

# Ensure entrypoint script is executable
RUN chmod +x /app/scripts/entrypoint.sh || true

ENTRYPOINT ["/app/scripts/entrypoint.sh"]
CMD ["/bin/sh"]
