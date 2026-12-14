FROM python:3.12-slim
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml ./
COPY app/ ./app/
COPY alembic.ini ./
COPY migrations/ ./migrations/
COPY ui/ ./ui/
RUN python -m pip install --no-cache-dir .
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
