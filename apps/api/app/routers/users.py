from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from ..db import get_session
from ..deps import get_current_user, require_roles
from ..models import User
from ..schemas import UserOut

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@router.get("/", response_model=list[UserOut])
def list_users(session: Session = Depends(get_session), _: User = Depends(require_roles("admin"))):
    return session.exec(select(User).order_by(User.id)).all()
