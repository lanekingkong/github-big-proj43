FROM python:3.12-slim

LABEL org.opencontainers.image.title="CodeForge"
LABEL org.opencontainers.image.description="AI-powered software engineering platform"
LABEL org.opencontainers.image.source="https://github.com/lanekingkong/codeforge"

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md ./
COPY codeforge/ codeforge/

RUN pip install --no-cache-dir -e .

# Default config directory
RUN mkdir -p .codeforge

ENTRYPOINT ["codeforge"]
CMD ["--help"]
