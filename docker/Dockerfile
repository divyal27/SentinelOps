# Stage 1: Build dependencies in an isolated layer
FROM python:3.12.10-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

COPY app/requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# Stage 2: Minimal non-root runtime image
FROM python:3.12.10-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# Create a dedicated non-root user and group (UID/GID 10001)
RUN groupadd --gid 10001 sentinel \
    && useradd --uid 10001 --gid 10001 --shell /usr/sbin/nologin --create-home sentinel

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --chown=sentinel:sentinel app/src ./src

USER sentinel

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
