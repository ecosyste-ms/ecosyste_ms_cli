FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml Readme.md LICENSE ./
COPY ecosystems_cli/ ./ecosystems_cli/

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# Run as non-root user
RUN useradd -m -s /bin/bash appuser
USER appuser

ENTRYPOINT ["ecosystems"]
CMD ["--help"]
