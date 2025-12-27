from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..deps import get_current_user, require_roles
from ..models import Ticket, User
from ..schemas import TicketCreateIn, TicketUpdateIn, TicketOut, ApprovalIn
from ..audit import log
from ..workflows import attach_workflow, approve_step, advance

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("/", response_model=TicketOut)
def create_ticket(payload: TicketCreateIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    t = Ticket(
        title=payload.title,
        description=payload.description,
        requester_id=user.id,
        status="New",
        updated_at=datetime.utcnow(),
    )
    session.add(t)
    session.commit()
    session.refresh(t)
    log(session, user.id, "ticket.create", "Ticket", t.id, {"title": t.title})
    return t

@router.get("/", response_model=list[TicketOut])
def list_tickets(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    # Requesters see their tickets; agents/admin see all
    if user.role in ("admin", "agent"):
        stmt = select(Ticket).order_by(Ticket.id.desc())
    else:
        stmt = select(Ticket).where(Ticket.requester_id == user.id).order_by(Ticket.id.desc())
    return session.exec(stmt).all()

@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    t = session.get(Ticket, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user.role not in ("admin", "agent") and t.requester_id != user.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return t

@router.patch("/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, payload: TicketUpdateIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    t = session.get(Ticket, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # Requesters can edit only their tickets and only title/description
    if user.role not in ("admin", "agent"):
        if t.requester_id != user.id:
            raise HTTPException(status_code=403, detail="Forbidden")
        for field in ("title", "description"):
            val = getattr(payload, field)
            if val is not None:
                setattr(t, field, val)
    else:
        # Agents/admin can update most fields
        for field, val in payload.model_dump(exclude_unset=True).items():
            setattr(t, field, val)

        # Attach workflow if provided
        if payload.workflow_id is not None:
            t = attach_workflow(session, t, payload.workflow_id)

    t.updated_at = datetime.utcnow()
    session.add(t)
    session.commit()
    session.refresh(t)
    log(session, user.id, "ticket.update", "Ticket", t.id, payload.model_dump(exclude_unset=True))
    return t

@router.post("/{ticket_id}/approve")
def approve(ticket_id: int, payload: ApprovalIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    t = session.get(Ticket, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket not found")
    appr = approve_step(session, t, user, payload.decision, payload.comment)
    log(session, user.id, "ticket.approve", "Ticket", t.id, {"decision": payload.decision})
    return {"ok": True, "approval_id": appr.id}

@router.post("/{ticket_id}/advance", response_model=TicketOut)
def advance_ticket(ticket_id: int, session: Session = Depends(get_session), user: User = Depends(require_roles("admin","agent"))):
    t = session.get(Ticket, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket not found")
    t = advance(session, t)
    log(session, user.id, "ticket.advance", "Ticket", t.id, {})
    return t
