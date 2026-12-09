# Starter API

A reusable FastAPI project scaffold managed with Pipenv.

## Requirements

- Python 3.13
- Pipenv

## Setup

Install Pipenv if it is not already available:

```powershell
python -m pip install --user pipenv
```

Install the locked application and development dependencies:

```powershell
python -m pipenv sync --dev
```

## Run the application

```powershell
python -m pipenv run python scripts/run.py
```

The API listens on <http://127.0.0.1:8000>. The registration endpoint accepts a
name and email and stores the user in a local SQLite database. A simulated
welcome email is scheduled after successful registration:

`POST /register`

```json
{"name": "Ada Lovelace", "email": "ada@example.com"}
```

The root endpoint (`GET /`) returns `{"message": "Hello, world!"}`.

FastAPI's interactive API documentation is available at <http://127.0.0.1:8000/docs>.

## Run tests

```powershell
python -m pipenv run pytest
```

## Project layout

```text
app/       FastAPI application
tests/     Automated tests
scripts/   Development and run scripts
Pipfile    Pipenv dependency definitions
Pipfile.lock
           Resolved dependency versions
```
