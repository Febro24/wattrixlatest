FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

WORKDIR /app

# System deps (git, build tools if needed)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
 && rm -rf /var/lib/apt/lists/*

# Install Python dependencies for all Python modules
COPY backend/requirements.txt simulation/requirements.txt ai/requirements.txt ./tmp-requirements/
RUN pip install --upgrade pip && \
    pip install -r tmp-requirements/backend/requirements.txt && \
    pip install -r tmp-requirements/simulation/requirements.txt && \
    pip install -r tmp-requirements/ai/requirements.txt && \
    rm -rf tmp-requirements

# Copy project
COPY . .

# Default command: run Django dev server
EXPOSE 8000
CMD ["python", "backend/manage.py", "runserver", "0.0.0.0:8000"]

