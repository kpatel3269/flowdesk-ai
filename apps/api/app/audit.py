from sqlmodel import Session
from .models import AuditLog

def log(session: Session, actor_id: int, action: str, entity_type: str, entity_id: int, meta: dict | None = None) -> None:
    entry = AuditLog(actor_id=actor_id, action=action, entity_type=entity_type, entity_id=entity_id, meta=meta or {})
    session.add(entry)
    session.commit()
