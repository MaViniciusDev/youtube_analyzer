FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
# libpq-dev and gcc might be needed for building psycopg if binary wheel fails,
# but we are using psycopg[binary] so it should be fine.
# curl/git are useful for debugging.
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry (optional) or just install via pip using requirements
# Since we provided pyproject.toml, let's use pip to install directly if possible,
# or install poetry. Let's use pip with a requirements export strategy or just pip install .
# For simplicity in this env, we will install dependencies via pip using the pyproject.toml
# Note: In a real prod setup, exporting requirements.txt is cleaner.
# Here we will install poetry to install dependencies.
RUN pip install poetry

COPY pyproject.toml poetry.lock* ./

# Configure poetry to not create a virtualenv
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

COPY . .

# Default entrypoint (can be overridden)
CMD ["celery", "-A", "app.worker", "worker", "--loglevel=info"]
