FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY pyproject.toml .

ENV PYTHONPATH=/app/src
ENV FEATURE_FLAGS_DB=/app/data/flags.db
RUN mkdir -p /app/data

EXPOSE 8008
CMD ["uvicorn", "feature_flags.api:app", "--host", "0.0.0.0", "--port", "8008"]
