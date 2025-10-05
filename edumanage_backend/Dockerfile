FROM python:3.12-slim

WORKDIR /app

# Copy requirements
COPY ./requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy shared + bot modules
COPY ./shared /app/shared
COPY ./bot /app/bot

# Copy backend folder (preserve name)
COPY ./edumanage_backend /app/edumanage_backend

# Copy gunicorn config
COPY ./edumanage_backend/gunicorn.conf.py /app/edumanage_backend/gunicorn.conf.py

EXPOSE 8000

CMD if [ "$ENV" = "dev" ]; then \
      echo "🚀 Starting in DEV mode (Uvicorn)"; \
      uvicorn edumanage_backend.main:app --host 0.0.0.0 --port 8000 --reload; \
    else \
      echo "🔥 Starting in PROD mode (Gunicorn)"; \
      gunicorn -c /app/edumanage_backend/gunicorn.conf.py edumanage_backend.main:app; \
    fi
