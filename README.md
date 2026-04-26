# Flask + PostgreSQL Workshop App

Simple Flask web app with one view that lists students registered to the **Web Programming** course and provides CRUD operations.

## 1. Install dependencies with pip

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Start PostgreSQL in a container

```powershell
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:16
```

## 3. Initialize schema and seed data

```powershell
python scripts\init_db.py
```

## 4. Run the Flask app

```powershell
flask --app app run --debug
```

Open `http://127.0.0.1:5000`.

## Environment variables

Defaults already match `docker-compose.yml`.  
If needed, set values from `.env.example` in your shell.

## Build and run with Docker image

Build image:

```powershell
docker build -t workshopapp:latest .
```

Run app container (it will seed DB on startup):

```powershell
docker run --rm -p 5000:5000 --network workshopapp_default --name workshopapp-web `
  -e DB_HOST=postgres -e DB_PORT=5432 -e DB_NAME=workshopapp -e DB_USER=postgres -e DB_PASSWORD=postgres `
  workshopapp:latest
```

Or run everything with compose:

```powershell
docker compose up -d --build
```
