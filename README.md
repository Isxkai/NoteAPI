# Notes API

A production-ready REST API built with FastAPI, PostgreSQL, and Redis. Features JWT authentication, per-user note management, Redis-based rate limiting, caching, and background task processing with retry logic.

---

## Features

- **Auth** — Signup, login, JWT access tokens (30 min expiry), bcrypt password hashing
- **Rate Limiting** — 5 failed login attempts triggers a 5-minute lockout via Redis
- **Password Reset** — Secure token-based reset flow with 5-minute expiring tokens in Redis
- **Caching** — `/me` endpoint cached in Redis (1-hour TTL) to reduce DB hits
- **Notes CRUD** — Create, read, update, delete notes with per-user access control
- **Background Tasks** — Async task runner with retry logic (up to 5 attempts) on login
- **Logging** — Structured file-based logging throughout (`logging.log`)
- **Dockerised** — Runs via Docker Compose with PostgreSQL and Redis

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL (psycopg2) |
| Cache / Rate Limiter | Redis |
| Auth | JWT (python-jose), OAuth2, bcrypt |
| Containerisation | Docker |

---

## Project Structure

```
notes-api/
├── main.py           # All routes and app logic
├── .env              # Environment variables (not committed)
├── .env.example      # Template for environment variables
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── logging.log       # Auto-generated at runtime
```

---

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Or Python 3.10+ with a running PostgreSQL and Redis instance

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/notes-api.git
cd notes-api
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Fill in your `.env`:

```env
DB_HOST=localhost
DB_NAME=notesdb
DB_USER=postgres
DB_PASSWORD=yourpassword
DB_PORT=5432

REDIS_HOST=localhost
REDIS_PORT=6379

SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
```

### 3. Set up the database

Run db/init.sql or
Run this SQL to create the required tables:

```sql
CREATE TABLE me (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    hashed_password BYTEA NOT NULL
);

CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES me(id),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 4. Run with Docker

```bash
docker compose up --build
```

### 4b. Or run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

API available at `http://localhost:8000`

Interactive docs at `http://localhost:8000/docs`

---

## API Reference

### Auth

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| POST | `/signup` | Register a new user | No |
| POST | `/login` | Login and get JWT token | No |
| GET | `/me` | Get current user's email | Yes |

### Password Reset

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| POST | `/request` | Request a password reset token | No |
| POST | `/verify` | Submit token and set new password | No |

### Notes

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| POST | `/notes` | Create a new note | Yes |
| GET | `/notes` | Get all notes for current user | Yes |
| PUT | `/notes/{note_id}` | Update a note | Yes |
| DELETE | `/notes/{note_id}` | Delete a note | Yes |

---

## Example Usage

### Signup
```bash
curl -X POST http://localhost:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'
```

### Login
```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'

# Response:
# { "access_token": "eyJ...", "token_type": "bearer" }
```

### Create a Note
```bash
curl -X POST http://localhost:8000/notes \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "My note", "content": "Hello world"}'
```

### Get All Notes
```bash
curl http://localhost:8000/notes \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Security Details

- Passwords hashed with **bcrypt** before storage — plaintext never stored
- JWT tokens signed with `HS256` and expire after **30 minutes**
- Rate limiting: **5 failed logins** → account locked for **5 minutes** (tracked in Redis)
- Password reset tokens are **randomly generated** (`secrets.token_urlsafe`), stored in Redis, and expire after **5 minutes**
- Notes are **user-scoped** — users can only access their own notes (enforced at DB query level)

---

## Background Tasks

On every successful login, a background task (`slowTask`) is triggered and managed by `run_with_retry` with up to 5 attempts. This simulates a real-world post-login job (e.g. audit logging, analytics ping) with failure handling and structured logging.

---

## Requirements

```
fastapi
uvicorn
psycopg2-binary
pydantic[email]
bcrypt
python-jose[cryptography]
redis
python-dotenv
```