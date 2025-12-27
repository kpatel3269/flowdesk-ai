from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from ..db import get_session
from ..deps import require_roles
from ..models import Ticket, User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary")
def summary(session: Session = Depends(get_session), _: User = Depends(require_roles("admin","agent"))):
    tickets = session.exec(select(Ticket)).all()
    by_status = {}
    by_priority = {}
    for t in tickets:
        by_status[t.status] = by_status.get(t.status, 0) + 1
        by_priority[t.priority] = by_priority.get(t.priority, 0) + 1

    # Simple throughput: tickets created in last 7 days
    since = datetime.utcnow() - timedelta(days=7)
    recent = [t for t in tickets if t.created_at >= since]

    return {
        "total": len(tickets),
        "by_status": by_status,
        "by_priority": by_priority,
        "created_last_7d": len(recent),
    }
