from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..db import get_session
from ..deps import get_current_user
from ..schemas import TriageIn, TriageOut
from ..models import User
from ..triage import triage

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/triage", response_model=TriageOut)
async def triage_text(payload: TriageIn, session: Session = Depends(get_session), _: User = Depends(get_current_user)):
    result = await triage(session, payload.text)
    return result
