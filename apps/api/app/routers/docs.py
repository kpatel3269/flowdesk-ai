from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..deps import require_roles, get_current_user
from ..models import Doc, User
from ..schemas import DocCreateIn, DocOut
from ..audit import log

router = APIRouter(prefix="/docs", tags=["docs"])

@router.post("/", response_model=DocOut)
def create_doc(payload: DocCreateIn, session: Session = Depends(get_session), user: User = Depends(require_roles("admin", "agent"))):
    doc = Doc(title=payload.title, content=payload.content, tags=payload.tags)
    session.add(doc)
    session.commit()
    session.refresh(doc)
    log(session, user.id, "doc.create", "Doc", doc.id, {"title": doc.title})
    return doc

@router.get("/", response_model=list[DocOut])
def list_docs(session: Session = Depends(get_session), _: User = Depends(get_current_user)):
    return session.exec(select(Doc).order_by(Doc.id.desc())).all()

@router.get("/{doc_id}", response_model=DocOut)
def get_doc(doc_id: int, session: Session = Depends(get_session), _: User = Depends(get_current_user)):
    doc = session.get(Doc, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Doc not found")
    return doc

@router.delete("/{doc_id}")
def delete_doc(doc_id: int, session: Session = Depends(get_session), user: User = Depends(require_roles("admin"))):
    doc = session.get(Doc, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Doc not found")
    session.delete(doc)
    session.commit()
    log(session, user.id, "doc.delete", "Doc", doc_id, {})
    return {"ok": True}
