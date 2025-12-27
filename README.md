# FlowDesk AI — AI-powered ticket triage + multi-step workflows (MVP)

**Tech Stack:** Next.js • FastAPI • PostgreSQL • Redis • Celery • Docker • JWT/RBAC  
**Highlights:** AI triage • Workflow engine • Async jobs • Audit trail • Dashboards

FlowDesk AI is a startup-style workflow/ticketing MVP that turns unstructured requests into structured tickets, routes them through approval-based workflows, and tracks activity end-to-end with audit logs and analytics.

## Quick start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

* Web: [http://localhost:3000](http://localhost:3000)
* API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

> Demo credentials are provided in `.env.example` for local development.

## What to demo (2 minutes)

1. Log in as admin
2. Create a workflow (e.g., “IT Access Request”: Approval → Fulfillment)
3. Create a ticket with an unstructured message
4. Run **AI Triage** → generates category/priority + suggested title/response
5. Assign workflow → move through steps → review audit trail
6. View dashboard metrics (counts by status/priority)

## AI mode

* Default: safe stub triage (no external calls)
* Real LLM triage:

  * `AI_PROVIDER=openai`
  * `OPENAI_API_KEY=...`

## Repo structure

* `apps/api` — FastAPI APIs, JWT auth/RBAC, workflow engine, audit logging
* `apps/worker` — Celery worker for async jobs (triage, SLA checks, notifications)
* `apps/web` — Next.js UI + dashboard charts
* `docker-compose.yml` — Postgres + Redis + services

## Technical notes

* Workflow engine with step transitions + approvals
* Async job processing with retries (Celery + Redis)
* Relational model in Postgres with indexes + pagination
* Dockerized dev environment for reproducible setup



