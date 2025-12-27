from __future__ import annotations
from datetime import datetime, timedelta
from sqlmodel import create_engine, Session, select
from .celery_app import celery
from .config import settings

# Reuse API models by importing from mounted /api_shared if present.
try:
    from app.models import Ticket  # type: ignore
except Exception:
    Ticket = None  # fallback

engine = create_engine(settings.DATABASE_URL, echo=False, pool_pre_ping=True)

@celery.task
def ping() -> dict:
    return {"ok": True, "time": datetime.utcnow().isoformat()}

@celery.task
def sla_check() -> dict:
    # Example: mark long-running tickets as "Waiting"
    if Ticket is None:
        return {"ok": False, "reason": "API models not available"}
    changed = 0
    with Session(engine) as session:
        cutoff = datetime.utcnow() - timedelta(hours=48)
        tickets = session.exec(select(Ticket).where(Ticket.status == "In Progress")).all()
        for t in tickets:
            if t.updated_at < cutoff:
                t.status = "Waiting"
                t.updated_at = datetime.utcnow()
                session.add(t)
                changed += 1
        session.commit()
    return {"ok": True, "changed": changed}
