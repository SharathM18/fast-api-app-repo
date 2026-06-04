# ============================================================
# Multi-stage Dockerfile — FastAPI User Service
#
# WHY MULTI-STAGE FOR PYTHON?
# Some packages (pydantic v2, cryptography) compile C extensions.
# Build stage: install gcc + compile
# Runtime stage: copy compiled packages only, discard build tools
# Result: lean image, smaller attack surface
#
# DISTROLESS FINAL IMAGE:
# gcr.io/distroless/python3-debian12
#   - No shell (/bin/sh does not exist)
#   - No package manager
#   - Attacker cannot exec in and install tools
#   - Only Python runtime + your app
# ============================================================

# ── Stage 1: Builder ──────────────────────────────────────────────────────────
FROM python:3.12-slim-bookworm AS builder

# Set working directory
WORKDIR /app

# Install uv — fast package manager
# Pinned version for reproducibility
COPY --from=ghcr.io/astral-sh/uv:0.7.8 /uv /usr/local/bin/uv

# Copy dependency definition files
COPY pyproject.toml .

# Install dependencies into /app/.venv
# --no-cache: don't keep uv download cache in image (keeps layer small)
# --no-dev: skip development dependencies (pytest, ruff etc.)
# --python: use the Python from this base image
RUN uv sync --no-cache --no-dev --python /usr/local/bin/python3

# Copy application source
COPY app/ ./app/

# ── Stage 2: Runtime (distroless) ─────────────────────────────────────────────
FROM gcr.io/distroless/python3-debian12 AS runtime

# Copy Python interpreter and standard library from builder
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY --from=builder /usr/local/bin/python3    /usr/local/bin/python3

# Copy installed packages from builder's virtual environment
COPY --from=builder /app/.venv/lib/python3.12/site-packages \
                    /usr/local/lib/python3.12/site-packages

# Copy application code
COPY --from=builder /app/app /app/app

WORKDIR /app

# Non-root user — distroless provides 'nonroot' user (uid 65532)
USER nonroot

# Expose port — document what port the app listens on
EXPOSE 8000

# Health check — Docker and Kubernetes use this
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["/usr/local/bin/python3", "-c", \
         "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]

# Start the app
# Using python -m uvicorn instead of uvicorn binary
# because distroless has no shell to resolve PATH
CMD ["/usr/local/bin/python3", "-m", "uvicorn", \
     "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000"]
