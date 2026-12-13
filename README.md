# Mini Task / Ticket Tracker — Assignment 1

A small full-stack ticket tracker built with **FastAPI, SQLite, Pydantic, Streamlit, pytest, and Git**. The API owns validation and persistence; Streamlit calls the API over HTTP rather than accessing SQLite directly.

## Features
- `GET /health` health check
- `POST /tickets` creates a ticket (HTTP 201)
- `GET /tickets` lists tickets; optional `priority` and `status` query filters
- `PATCH /tickets/{ticket_id}` updates status and/or priority; missing IDs return 404
- `DELETE /tickets/{ticket_id}` deletes a ticket; missing IDs return 404
- Pydantic validation returns 422 for blank titles and unsupported priority/status values
- Streamlit UI creates, views, filters, updates, and deletes tickets
- SQLite stores tickets persistently, including UTC `created_at` timestamps
- pytest tests use `tmp_path` and do not touch the working `tickets.db`

## Requirements
Python 3.10+ recommended. Run commands from this project folder.

### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS / Linux / Windows Git Bash
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

The `.env` file is local configuration and must not be committed.

## Run the application
Open two terminals and activate the same virtual environment in both.

**Terminal 1 — API**
```bash
uvicorn app.main:app --reload
```
- API base: http://127.0.0.1:8000
- Interactive Swagger docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

**Terminal 2 — Streamlit**
```bash
streamlit run ui/streamlit_app.py
```
Streamlit opens at http://localhost:8501. It needs the API to be running.

## Run tests
```bash
pytest -v
```
Tests create a temporary SQLite database for each test. They cover health, create/list, update, invalid inputs, 404 behavior, filters, and deletion.

## Git hygiene
```bash
git init
git add app ui tests requirements.txt .env.example .gitignore README.md
git commit -m "Build mini ticket tracker API and UI"
```
`.gitignore` excludes `.venv/`, `.env`, SQLite database files, Python cache files, and pytest cache. Never add secrets or your local database to Git.

## Two-minute demo outline
1. Show the Streamlit page and create a ticket with a chosen priority.
2. Show it in the ticket list and change its status to `in_progress` or `done`.
3. Open FastAPI `/docs` and point out the create/list/update endpoints.
4. Run `pytest -v` and show the passing tests.
5. Explain the design choice: SQL is isolated in `app/db.py` and uses parameterized placeholders (`?`), while Pydantic validates API input before it reaches the database.

## API examples
Create:
```json
{"title": "Prepare demo", "description": "Show the app to the instructor", "priority": "high"}
```
Update:
```json
{"status": "in_progress", "priority": "medium"}
```
Filter:
```text
GET /tickets?priority=high&status=open
```
