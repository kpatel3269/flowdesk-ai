from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..deps import require_roles, get_current_user
from ..models import Workflow, WorkflowStep, User
from ..schemas import WorkflowCreateIn, WorkflowOut
from ..audit import log

router = APIRouter(prefix="/workflows", tags=["workflows"])

@router.post("/", response_model=WorkflowOut)
def create_workflow(payload: WorkflowCreateIn, session: Session = Depends(get_session), user: User = Depends(require_roles("admin", "agent"))):
    wf = Workflow(name=payload.name, description=payload.description)
    session.add(wf)
    session.commit()
    session.refresh(wf)

    for s in payload.steps:
        step = WorkflowStep(
            workflow_id=wf.id,
            order=s.order,
            title=s.title,
            step_type=s.step_type,
            required_role=s.required_role,
            config=s.config,
        )
        session.add(step)
    session.commit()

    steps = session.exec(select(WorkflowStep).where(WorkflowStep.workflow_id == wf.id).order_by(WorkflowStep.order)).all()
    log(session, user.id, "workflow.create", "Workflow", wf.id, {"name": wf.name, "steps": len(steps)})
    return WorkflowOut(
        id=wf.id,
        name=wf.name,
        description=wf.description,
        created_at=wf.created_at,
        steps=[{"id": st.id, "order": st.order, "title": st.title, "step_type": st.step_type, "required_role": st.required_role, "config": st.config} for st in steps],
    )

@router.get("/", response_model=list[WorkflowOut])
def list_workflows(session: Session = Depends(get_session), _: User = Depends(get_current_user)):
    wfs = session.exec(select(Workflow).order_by(Workflow.id.desc())).all()
    out = []
    for wf in wfs:
        steps = session.exec(select(WorkflowStep).where(WorkflowStep.workflow_id == wf.id).order_by(WorkflowStep.order)).all()
        out.append(WorkflowOut(
            id=wf.id, name=wf.name, description=wf.description, created_at=wf.created_at,
            steps=[{"id": st.id, "order": st.order, "title": st.title, "step_type": st.step_type, "required_role": st.required_role, "config": st.config} for st in steps]
        ))
    return out

@router.delete("/{workflow_id}")
def delete_workflow(workflow_id: int, session: Session = Depends(get_session), user: User = Depends(require_roles("admin"))):
    wf = session.get(Workflow, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    steps = session.exec(select(WorkflowStep).where(WorkflowStep.workflow_id == wf.id)).all()
    for s in steps:
        session.delete(s)
    session.delete(wf)
    session.commit()
    log(session, user.id, "workflow.delete", "Workflow", workflow_id, {})
    return {"ok": True}
