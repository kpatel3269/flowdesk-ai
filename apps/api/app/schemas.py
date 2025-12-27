from __future__ import annotations
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    email: EmailStr
    name: str
    role: str
    created_at: datetime

class RegisterIn(BaseModel):
    email: EmailStr
    name: str
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TicketCreateIn(BaseModel):
    title: str
    description: str

class TicketUpdateIn(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assignee_id: Optional[int] = None
    workflow_id: Optional[int] = None

class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    priority: str
    status: str
    requester_id: int
    assignee_id: Optional[int]
    workflow_id: Optional[int]
    current_step_id: Optional[int]
    created_at: datetime
    updated_at: datetime

class WorkflowStepIn(BaseModel):
    order: int
    title: str
    step_type: str = "approval"
    required_role: str = "agent"
    config: Dict[str, Any] = {}

class WorkflowCreateIn(BaseModel):
    name: str
    description: str = ""
    steps: List[WorkflowStepIn]

class WorkflowOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
    steps: List[Dict[str, Any]]

class ApprovalIn(BaseModel):
    decision: str  # approved/rejected
    comment: str = ""

class DocCreateIn(BaseModel):
    title: str
    content: str
    tags: str = ""

class DocOut(BaseModel):
    id: int
    title: str
    content: str
    tags: str
    created_at: datetime

class TriageIn(BaseModel):
    text: str

class TriageOut(BaseModel):
    category: str
    priority: str
    suggested_title: str
    suggested_workflow_id: Optional[int] = None
    suggested_response: str
    citations: List[Dict[str, Any]] = []
