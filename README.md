# FlowDesk AI — AI-powered ticket triage + multi-step workflows (MVP)

A startup-style MVP that:
- turns messy inbound requests into structured tickets,
- routes them through multi-step approval workflows (human-in-the-loop),
- logs every action (audit trail),
- shows dashboards with basic analytics.

## Quick start (Docker)

1) Install Docker Desktop  
2) From the repo root:

```bash
cp .env.example .env
docker compose up --build
```

- Web: http://localhost:3000  
- API: http://localhost:8000/docs  

Default admin is seeded on first boot:
- Email: `admin@flowdesk.local`
- Password: `admin123`

> Change these in `.env` before showing recruiters.

## Demo script (2 minutes)
1) Login as admin  
2) Create a Workflow (e.g., “IT Access Request”: Approval → Fulfillment)  
3) Add a few “Docs” (policies/FAQs)  
4) Create a Ticket (as requester) with a messy message  
5) Click “AI Triage” → watch category/priority/workflow suggestion  
6) Assign workflow → run approval → approve/advance steps  
7) Dashboard shows counts + throughput

## Optional: real AI
By default, the app uses a safe **stub triage** (no external calls).
If you want real LLM triage, set:

- `AI_PROVIDER=openai`
- `OPENAI_API_KEY=...`

(Uses HTTPS via `httpx` — no extra SDK required.)

## Repo structure
- `apps/api` — FastAPI + SQLModel + JWT Auth + RBAC + Workflow engine + Audit logs
- `apps/worker` — Celery worker for async tasks (triage, SLA checks, notifications)
- `apps/web` — Next.js (App Router) + TypeScript UI + dashboard charts
- `docker-compose.yml` — Postgres + Redis + services

## Tech highlights (what to say in interviews)
- Multi-tenant-ready patterns (org_id fields + RBAC)
- Async background jobs (Celery + Redis)
- Workflow engine with approvals + audit trail
- Simple RAG-like “doc hints” + citations
- Dockerized local dev + reproducible environment
