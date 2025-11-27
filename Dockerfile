FROM python:3.11-slim

WORKDIR /app

# Install system dependencies if needed (e.g. for certain python libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install poetry or pip. Using pip with requirements.txt derived from poetry is simpler for final image,
# but let's just use pip install . since we have pyproject.toml
# We need poetry to export requirements or just install via pip if pyproject.toml is standard.
# Let's use pip to install poetry and then install deps.
RUN pip install poetry

COPY pyproject.toml poetry.lock* ./

# Configure poetry to not create virtualenv inside docker
RUN poetry config virtualenvs.create false

# Install dependencies
# If poetry.lock exists it uses it, else resolves
RUN poetry install --no-interaction --no-ansi --no-root

COPY . .

# Install the app package itself
RUN poetry install --no-interaction --no-ansi

CMD ["./start.sh"]

