FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \ 
    PYTHONUNBUFFERED=1 \ 
    FLASK_APP=app \
    FLASK_RUN_HOST=0.0.0.0 \
    FLASK_RUN_PORT=5000 \
    DB_HOST=postgres \
    DB_PORT=5432 \
    DB_NAME=workshopapp \
    DB_USER=postgres \
    DB_PASSWORD=postgres

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Seed database on container startup before serving the app.
CMD ["sh", "-c", "python scripts/init_db.py && flask run"]
