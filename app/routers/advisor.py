from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.services import advisor_service

router = APIRouter(prefix="/api/advisor", tags=["Advisor"])


@router.get("/suggestion")
def suggestion(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return advisor_service.get_suggestion(db, user)
