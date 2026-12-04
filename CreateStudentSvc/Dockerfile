FROM python:3.15.2-alpine3.24 AS builder

WORKDIR /app

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.15.2-alpine3.24

RUN apk add --no-cache curl

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    PGHOST=database \
    PGPORT=5432 \
    PORT=5003 \
    HOST=0.0.0.0

COPY --from=builder /opt/venv /opt/venv

COPY services ./services
COPY app.py .

EXPOSE 5003

CMD ["sh", "-c", "exec gunicorn --bind ${HOST}:${PORT} --access-logfile - --error-logfile - app:app"]
