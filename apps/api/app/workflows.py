from __future__ import annotations
from datetime import datetime
from typing import Optional
from sqlmodel import Session, select
from fastapi import HTTPException
from .models import Workflow, WorkflowStep, Ticket, Approval, User

def attach_workflow(session: Session, ticket: Ticket, workflow_id: int) -> Ticket:
    wf = session.get(Workflow, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    steps = session.exec(select(WorkflowStep).where(WorkflowStep.workflow_id == workflow_id).order_by(WorkflowStep.order)).all()
    if not steps:
        raise HTTPException(status_code=400, detail="Workflow has no steps")

    ticket.workflow_id = workflow_id
    ticket.current_step_id = steps[0].id
    ticket.status = "In Progress"
    ticket.updated_at = datetime.utcnow()
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket

def _step(session: Session, step_id: int) -> WorkflowStep:
    s = session.get(WorkflowStep, step_id)
    if not s:
        raise HTTPException(status_code=404, detail="Step not found")
    return s

def advance(session: Session, ticket: Ticket) -> Ticket:
    if not ticket.workflow_id or not ticket.current_step_id:
        raise HTTPException(status_code=400, detail="Ticket has no workflow attached")

    current = _step(session, ticket.current_step_id)

    # If approval step, must have an approved decision
    if current.step_type == "approval":
        appr = session.exec(select(Approval).where(Approval.ticket_id == ticket.id, Approval.step_id == current.id)).first()
        if not appr or appr.decision != "approved":
            raise HTTPException(status_code=400, detail="Approval required before advancing")

    steps = session.exec(select(WorkflowStep).where(WorkflowStep.workflow_id == ticket.workflow_id).order_by(WorkflowStep.order)).all()
    idx = next((i for i, s in enumerate(steps) if s.id == current.id), None)
    if idx is None:
        raise HTTPException(status_code=400, detail="Workflow step mismatch")

    if idx == len(steps) - 1:
        ticket.status = "Done"
        ticket.current_step_id = None
    else:
        ticket.current_step_id = steps[idx + 1].id
        ticket.status = "In Progress"

    ticket.updated_at = datetime.utcnow()
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket

def approve_step(session: Session, ticket: Ticket, approver: User, decision: str, comment: str = "") -> Approval:
    if not ticket.current_step_id:
        raise HTTPException(status_code=400, detail="Ticket has no active step")
    step = _step(session, ticket.current_step_id)
    if step.step_type != "approval":
        raise HTTPException(status_code=400, detail="Current step is not an approval step")

    if approver.role not in ("admin", step.required_role):
        raise HTTPException(status_code=403, detail="Not allowed to approve this step")

    appr = session.exec(select(Approval).where(Approval.ticket_id == ticket.id, Approval.step_id == step.id)).first()
    if not appr:
        appr = Approval(ticket_id=ticket.id, step_id=step.id, approver_id=approver.id)
    appr.decision = decision
    appr.comment = comment
    appr.decided_at = datetime.utcnow()
    session.add(appr)

    # If rejected, ticket becomes Rejected and stops
    if decision == "rejected":
        ticket.status = "Rejected"
        ticket.current_step_id = None
        ticket.updated_at = datetime.utcnow()
        session.add(ticket)

    session.commit()
    session.refresh(appr)
    return appr
