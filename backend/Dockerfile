# syntax=docker/dockerfile:1
# ── Cactus backend: Django 5.2 + DRF + Channels (Daphne ASGI) ──

FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Static files are collected at build time (WhiteNoise serves them).
# A throwaway key is enough for collectstatic; the real one comes from the environment at runtime.
RUN DJANGO_SECRET_KEY=build-only-collectstatic DJANGO_DEBUG=false \
    python manage.py collectstatic --noinput

# Run as an unprivileged user; media/ holds the generated TTS audio cache.
RUN useradd --create-home --uid 1000 cactus \
    && mkdir -p /app/media \
    && chown -R cactus:cactus /app/media \
    && chmod +x /app/docker/entrypoint.sh
USER cactus

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health/', timeout=4).status == 200 else 1)"

ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "--proxy-headers", "cactus_core.asgi:application"]
