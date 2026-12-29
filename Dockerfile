FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash appuser

COPY pyproject.toml LICENSE README.md /app/
COPY src /app/src
COPY apps /app/apps
COPY config /app/config
COPY templates /app/templates
COPY static /app/static
COPY manage.py /app/

RUN pip install --no-cache-dir ".[server]" \
    && mkdir -p /app/staticfiles /app/media \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 4140

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS "http://127.0.0.1:${PORT:-4140}/api/v1/health" || exit 1

CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_hexagrams && python manage.py seed_interpretation_data && python manage.py collectstatic --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-4140}"]
