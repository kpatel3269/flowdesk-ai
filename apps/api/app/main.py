from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from .config import settings
from .db import init_db, engine
from .models import User, Workflow, WorkflowStep, Doc
from .security import hash_password

from .routers import auth, users, tickets, workflows, docs, ai, dashboard

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()
    seed_admin_and_basics()

def seed_admin_and_basics():
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.email == settings.SEED_ADMIN_EMAIL)).first()
        if not admin:
            admin = User(
                email=settings.SEED_ADMIN_EMAIL,
                name="Admin",
                role="admin",
                password_hash=hash_password(settings.SEED_ADMIN_PASSWORD),
            )
            session.add(admin)
            session.commit()

        # Seed a default workflow if none exists
        wf = session.exec(select(Workflow)).first()
        if not wf:
            wf = Workflow(name="IT Access Request", description="Approve access, then fulfill.")
            session.add(wf)
            session.commit()
            session.refresh(wf)

            steps = [
                WorkflowStep(workflow_id=wf.id, order=1, title="Manager Approval", step_type="approval", required_role="agent", config={"note": "Verify need + least privilege"}),
                WorkflowStep(workflow_id=wf.id, order=2, title="Fulfillment", step_type="fulfillment", required_role="agent", config={"checklist": ["Grant access", "Confirm login works"]}),
            ]
            for s in steps:
                session.add(s)
            session.commit()

        # Seed a couple docs
        d = session.exec(select(Doc)).first()
        if not d:
            session.add(Doc(title="Access Policy", tags="access,policy", content="Access requests require manager approval. Use least privilege and document changes."))
            session.add(Doc(title="Bug Report Checklist", tags="bug,triage", content="Include reproduction steps, screenshots, timestamps, and error messages/logs."))
            session.commit()

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tickets.router)
app.include_router(workflows.router)
app.include_router(docs.router)
app.include_router(ai.router)
app.include_router(dashboard.router)
