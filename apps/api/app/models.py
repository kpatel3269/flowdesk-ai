from __future__ import annotations
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    name: str
    role: str = Field(default="requester")  # admin | agent | requester
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    tickets_created: List["Ticket"] = Relationship(back_populates="requester", sa_relationship_kwargs={"foreign_keys": "[Ticket.requester_id]"})
    tickets_assigned: List["Ticket"] = Relationship(back_populates="assignee", sa_relationship_kwargs={"foreign_keys": "[Ticket.assignee_id]"})


class Workflow(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

    steps: List["WorkflowStep"] = Relationship(back_populates="workflow")


class WorkflowStep(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_id: int = Field(foreign_key="workflow.id", index=True)
    order: int = Field(index=True)
    title: str
    step_type: str = Field(default="approval")  # approval | fulfillment | info
    required_role: str = Field(default="agent")  # who can complete this step
    config: dict = Field(default_factory=dict, sa_column=Column(JSON))

    workflow: Workflow = Relationship(back_populates="steps")


class Ticket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    category: str = Field(default="General")
    priority: str = Field(default="Medium")  # Low/Medium/High/Urgent
    status: str = Field(default="New")  # New/In Progress/Waiting/Done/Rejected

    requester_id: int = Field(foreign_key="user.id", index=True)
    assignee_id: Optional[int] = Field(default=None, foreign_key="user.id", index=True)

    workflow_id: Optional[int] = Field(default=None, foreign_key="workflow.id", index=True)
    current_step_id: Optional[int] = Field(default=None, foreign_key="workflowstep.id", index=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    requester: User = Relationship(back_populates="tickets_created", sa_relationship_kwargs={"foreign_keys": "[Ticket.requester_id]"})
    assignee: Optional[User] = Relationship(back_populates="tickets_assigned", sa_relationship_kwargs={"foreign_keys": "[Ticket.assignee_id]"})


class Approval(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: int = Field(foreign_key="ticket.id", index=True)
    step_id: int = Field(foreign_key="workflowstep.id", index=True)
    approver_id: int = Field(foreign_key="user.id", index=True)
    decision: str = Field(default="pending")  # pending/approved/rejected
    comment: str = ""
    decided_at: Optional[datetime] = None


class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    actor_id: int = Field(index=True)
    action: str = Field(index=True)  # e.g., ticket.create, ticket.approve
    entity_type: str = Field(index=True)  # Ticket/Workflow/Doc
    entity_id: int = Field(index=True)
    meta: dict = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Doc(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    content: str
    tags: str = ""  # comma-separated
    created_at: datetime = Field(default_factory=datetime.utcnow)
