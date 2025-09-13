# Multi-stage build for production-ready CSV Analyzer
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create and activate virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements
COPY pyproject.toml /tmp/
WORKDIR /tmp

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -e .

# Production stage
FROM python:3.11-slim as production

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH"

# Create non-root user
RUN groupadd -r csvanalyzer && useradd -r -g csvanalyzer csvanalyzer

# Copy virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv

# Create app directory
WORKDIR /app

# Copy application code
COPY src/ ./src/
COPY pyproject.toml ./
COPY README.md ./

# Install the application
RUN pip install -e .

# Create data directory for CSV files
RUN mkdir -p /app/data && chown -R csvanalyzer:csvanalyzer /app

# Switch to non-root user
USER csvanalyzer

# Set default command
ENTRYPOINT ["csv-analyzer"]
CMD ["--help"]

# Expose volume for data files
VOLUME ["/app/data"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD csv-analyzer --help || exit 1

# Labels for metadata
LABEL maintainer="AI-PRO Team <team@ai-pro.com>" \
      version="1.0.0" \
      description="Production-ready CSV data analysis tool" \
      org.opencontainers.image.source="https://github.com/ai-pro/csv-analyzer"