# AI Meeting Assistant

A production-ready SaaS platform that automatically records, transcribes, summarizes, and
analyzes meetings — generating action items, follow-up emails, and letting you chat with any
past meeting using AI.

## Tech Stack

| Layer      | Technology |
|------------|------------|
| Frontend   | React 19, TypeScript, Vite, Tailwind CSS, React Query, React Hook Form, Zod, Framer Motion |
| Backend    | FastAPI, Python 3.12, SQLAlchemy, Alembic, PostgreSQL, JWT Auth, Redis, Celery |
| AI         | LangChain, Google Gemini API, OpenAI Whisper, ChromaDB, Sentence Transformers (RAG) |
| Storage    | Local disk (dev) or any S3-compatible bucket (prod) |
| Deployment | Docker, Docker Compose, GitHub Actions, Nginx |

## Architecture

```
                        ┌────────────┐
                        │   Nginx    │  ← single entrypoint (port 80)
                        └─────┬──────┘
                 ┌────────────┴────────────┐
                 ▼                         ▼
         ┌──────────────┐          ┌──────────────┐
         │   Frontend   │          │   Backend    │
         │ React + Vite │          │   FastAPI    │
         └──────────────┘          └──────┬───────┘
                                           │
                  ┌────────────────────────┼────────────────────────┐
                  ▼                        ▼                        ▼
          ┌──────────────┐        ┌──────────────┐         ┌───────────────┐
          │  PostgreSQL  │        │    Redis     │         │ Celery Worker │
          │  (metadata)  │        │ (broker/     │◄────────┤  + Beat       │
          └──────────────┘        │  rate limit) │         │ (async AI     │
                                   └──────────────┘         │  pipeline)    │
                                                             └───────┬───────┘
                                                                     ▼
                                                      Whisper → Gemini → ChromaDB
```

Uploading a meeting returns immediately; a Celery task handles transcription, embedding,
summarization, and action-item extraction in the background, updating `Meeting.status` at
each stage so the frontend can poll and show live progress.

## Quick Start (Docker Compose)

**Prerequisites:** Docker & Docker Compose installed. A [Google AI Studio](https://aistudio.google.com/apikey) API key for Gemini.

```bash
# 1. Clone and configure environment
cp backend/.env.example backend/.env
# Edit backend/.env and set GOOGLE_API_KEY at minimum. SECRET_KEY should be a long random string.

cp frontend/.env.example frontend/.env

# 2. Launch everything
docker compose up --build

# 3. Open the app
# Frontend:      http://localhost        (via Nginx reverse proxy)
# API docs:      http://localhost/api/docs
# Backend direct: http://localhost:8000
```

The backend container automatically runs `alembic upgrade head` and `seed.py` on startup,
creating demo accounts:

| Role  | Email            | Password      |
|-------|------------------|---------------|
| Admin | admin@demo.com   | Admin@12345   |
| User  | demo@demo.com    | Demo@12345    |

## Running Without Docker (local dev)

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set POSTGRES_SERVER=localhost, REDIS_HOST=localhost, GOOGLE_API_KEY=...

# Requires local Postgres + Redis running
alembic upgrade head
python seed.py
uvicorn app.main:app --reload

# In separate terminals:
celery -A app.tasks.celery_app worker --loglevel=info
celery -A app.tasks.celery_app beat --loglevel=info
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env   # VITE_API_BASE_URL=http://localhost:8000/api/v1
npm run dev             # http://localhost:5173
```

## Running Tests

```bash
# Backend (uses an in-memory SQLite DB, no external services required)
cd backend
pytest -v

# Frontend
cd frontend
npm run build   # type-checks and builds
```

## Project Structure

```
ai-meeting-assistant/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # REST route handlers
│   │   ├── core/               # config, security, database
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/           # business logic (auth, AI, export, storage...)
│   │   ├── repositories/       # DB access layer
│   │   ├── tasks/               # Celery async pipeline
│   │   └── main.py             # FastAPI app entrypoint
│   ├── alembic/                # DB migrations
│   ├── tests/                  # pytest suite
│   ├── seed.py                 # demo data seeder
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/         # ui/, layout/, meetings/, chat/
│   │   ├── pages/               # one file per route
│   │   ├── services/            # API client layer
│   │   ├── contexts/            # AuthContext
│   │   └── types/                # shared TypeScript types
│   └── Dockerfile
├── nginx/nginx.conf            # reverse proxy: routes /api → backend, / → frontend
├── docker-compose.yml
└── .github/workflows/ci.yml    # backend tests, frontend build, docker build
```

## Key API Endpoints

Full interactive docs are available at `/api/docs` (Swagger) once running. Highlights:

- `POST /api/v1/auth/register` · `/login` · `/refresh` · `/forgot-password` · `/reset-password`
- `POST /api/v1/meetings/upload` — multipart upload, kicks off async processing
- `GET  /api/v1/meetings/{id}` — poll for status (`uploaded → transcribing → summarizing → completed`)
- `GET  /api/v1/meetings/{id}/transcript` · `/summary` · `/tasks`
- `POST /api/v1/chat` — RAG question-answering over a meeting's transcript
- `POST /api/v1/follow-up-email` — generate an editable, tone-matched email
- `GET  /api/v1/meetings/{id}/transcript/export?format=pdf|docx|md|txt|json`
- `GET  /api/v1/analytics/dashboard` · `/analytics/meetings/{id}`
- `GET  /api/v1/admin/stats` · `/admin/users` · `/admin/meetings` (admin role required)

## Security Notes for Production

- Replace `SECRET_KEY` with a securely generated random value; never reuse the example.
- Set `DEBUG=False` and configure real SMTP credentials so verification/reset emails send.
- Switch `STORAGE_BACKEND=s3` and provide AWS credentials for durable file storage.
- Put the app behind HTTPS (terminate TLS at Nginx or a load balancer in front of it).
- Rate limiting is enabled per-route via Redis; tune `RATE_LIMIT_PER_MINUTE` as needed.

## Notes on the AI Pipeline

- **Transcription** uses local Whisper (`WHISPER_MODEL` in `.env`, default `base`). Speaker
  labeling uses a pause-based heuristic; swap in `pyannote.audio` behind
  `TranscriptionService` for production-grade diarization.
- **Summarization & action items** use Gemini via LangChain with structured-JSON prompts.
- **RAG chat** chunks transcripts, embeds them with Sentence Transformers, stores vectors in
  a per-meeting ChromaDB collection, and grounds answers in retrieved chunks.
- AI credits are deducted per processed meeting (`ai_credits` on the `User` model) as a simple
  usage-metering mechanism you can wire up to billing.
#
#   A I - M e e t i n g - A s s i s t  
 