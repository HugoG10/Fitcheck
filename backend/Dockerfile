FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production

COPY pyproject.toml ./
COPY app ./app

RUN python -m pip install --no-cache-dir .

EXPOSE 8000

# Railway injects PORT. Local container runs can omit it and use 8000.
CMD ["sh", "-c", "exec uvicorn app.main:create_app --factory --host 0.0.0.0 --port ${PORT:-8000}"]
