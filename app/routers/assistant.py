from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.rag import assistant
from app.schemas import AskRequest

router = APIRouter(prefix="/api/assistant", tags=["AI Assistant (RAG + Text-to-SQL)"])


@router.post("/ask")
def ask(data: AskRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return assistant.ask(db, user, data.question)


@router.get("/history")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = assistant.get_history(db, user)
    return [
        {"question": r.question, "route": r.route, "answer": r.answer, "sql": r.sql_query, "asked_at": r.created_at}
        for r in rows
    ]
