from __future__ import annotations
from typing import List, Dict, Any, Optional
import re
import httpx
from sqlmodel import Session, select
from .config import settings
from .models import Doc, Workflow

PRIORITY_WORDS = {
    "urgent": "Urgent",
    "asap": "Urgent",
    "immediately": "Urgent",
    "high": "High",
    "critical": "Urgent",
    "can't access": "High",
    "cannot access": "High",
    "blocked": "High",
}
CATEGORY_RULES = [
    ("Access", [r"access", r"login", r"permission", r"role", r"account"]),
    ("Billing", [r"invoice", r"charge", r"payment", r"billing"]),
    ("Bug", [r"error", r"exception", r"crash", r"bug", r"500", r"stack trace"]),
    ("Request", [r"request", r"please add", r"feature", r"enable"]),
]

def _stub_triage(text: str) -> Dict[str, Any]:
    t = text.lower()
    priority = "Medium"
    for k, v in PRIORITY_WORDS.items():
        if k in t:
            priority = v
            break

    category = "General"
    for cat, patterns in CATEGORY_RULES:
        if any(re.search(p, t) for p in patterns):
            category = cat
            break

    # Suggested title: first sentence trimmed
    suggested_title = re.split(r"[\n\.\!\?]", text.strip())[0][:80] or "New request"
    resp = (
        "Thanks — I created a ticket and routed it to the right workflow. "
        "If you can share any screenshots/logs and the exact time it happened, we can resolve it faster."
    )
    return {
        "category": category,
        "priority": priority,
        "suggested_title": suggested_title,
        "suggested_response": resp,
    }

async def _openai_triage(text: str) -> Dict[str, Any]:
    # Minimal HTTPS call (no SDK). Uses Responses API shape that can evolve; keep it simple.
    # If this breaks later, the app still works with AI_PROVIDER=stub.
    headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}", "Content-Type": "application/json"}
    prompt = (
        "You are an ops triage assistant. Return JSON with keys: "
        "category, priority, suggested_title, suggested_response.
"
        "Allowed categories: Access, Billing, Bug, Request, General.
"
        "Allowed priorities: Low, Medium, High, Urgent.

"
        f"Text:
{text}
"
    )
    payload = {

        "model": settings.OPENAI_MODEL,
        "input": prompt,
        "temperature": 0.2,
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post("https://api.openai.com/v1/responses", headers=headers, json=payload)
        r.raise_for_status()
        data = r.json()
    # Try to extract text output; then parse JSON inside it
    out_text = ""
    try:
        for item in data.get("output", []):
            for c in item.get("content", []):
                if c.get("type") == "output_text":
                    out_text += c.get("text", "")
    except Exception:
        pass
    # Best-effort JSON parse
    import json
    m = re.search(r"\{.*\}", out_text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    return _stub_triage(text)

def find_doc_hints(session: Session, text: str, limit: int = 3) -> List[Dict[str, Any]]:
    # Simple "RAG-like" hints: keyword search in docs (works everywhere).
    q = text.lower().strip()
    if not q:
        return []
    stmt = select(Doc).where(Doc.content.ilike(f"%{q[:32]}%") | Doc.title.ilike(f"%{q[:32]}%")).limit(limit)
    docs = session.exec(stmt).all()
    return [{"doc_id": d.id, "title": d.title} for d in docs]

def suggest_workflow(session: Session, category: str) -> Optional[int]:
    # Minimal heuristic: match workflow name by category keyword.
    stmt = select(Workflow)
    workflows = session.exec(stmt).all()
    cat = category.lower()
    for wf in workflows:
        if cat in wf.name.lower():
            return wf.id
    return workflows[0].id if workflows else None

async def triage(session: Session, text: str) -> Dict[str, Any]:
    base = _stub_triage(text)
    if settings.AI_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        try:
            base = await _openai_triage(text)
        except Exception:
            base = _stub_triage(text)

    citations = find_doc_hints(session, text)
    wf_id = suggest_workflow(session, base.get("category", "General"))
    return {
        "category": base.get("category", "General"),
        "priority": base.get("priority", "Medium"),
        "suggested_title": base.get("suggested_title", "New request"),
        "suggested_workflow_id": wf_id,
        "suggested_response": base.get("suggested_response", "Thanks — we'll take a look."),
        "citations": citations,
    }
