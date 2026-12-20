"""The AI assistant: a router that picks between Text-to-SQL (your data) and RAG (finance knowledge)."""
import re

from sqlalchemy.orm import Session

from app.models import ChatHistory, User
from app.rag import llm, text_to_sql
from app.rag.vector_store import get_vector_store

PERSONAL_WORDS = re.compile(r"\b(my|i spent|i earned|i have|did i|do i|am i|how much did i)\b", re.IGNORECASE)

ROUTER_PROMPT = (
    "Classify the user's question. Answer with one word.\n"
    "DATA = it asks about the user's OWN recorded income, expenses, investments or goals "
    "(totals, comparisons, lists, progress).\n"
    "KNOWLEDGE = it asks a general finance question or concept (what is SIP, how does ELSS work...).\n"
    "Answer DATA or KNOWLEDGE only."
)


def route_question(question: str) -> str:
    """Return 'data' or 'knowledge'. Uses the LLM; falls back to simple keyword matching."""
    if llm.is_configured():
        try:
            label = llm.chat(
                [{"role": "system", "content": ROUTER_PROMPT}, {"role": "user", "content": question}],
                temperature=0,
                max_tokens=512,
            ).strip().upper()
            if label.startswith("DATA"):
                return "data"
            if label.startswith("KNOWLEDGE"):
                return "knowledge"
        except Exception:
            pass  # fall through to the keyword rule
    return "data" if PERSONAL_WORDS.search(question) else "knowledge"


def answer_knowledge_question(question: str) -> dict:
    """RAG: retrieve the 3 most relevant chunks, then let the LLM answer from them only."""
    hits = get_vector_store().search(question, k=3)
    sources = [{"source": h["source"], "score": round(h["score"], 3), "text": h["text"]} for h in hits]

    if not llm.is_configured():
        passages = "\n\n".join(h["text"] for h in hits[:2])
        answer = f"(AI model not configured, so here are the most relevant passages instead.)\n\n{passages}"
        return {"route": "knowledge", "answer": answer, "sql": None, "rows": None, "sources": sources}

    context = "\n\n".join(f"[{n}] (source: {h['source']})\n{h['text']}" for n, h in enumerate(hits, start=1))
    answer = llm.chat(
        [
            {
                "role": "system",
                "content": (
                    "You are SmartNivesh's finance education assistant. Answer using ONLY the context below. "
                    "If the context does not contain the answer, say you don't have that in your knowledge base. "
                    "Keep it under 150 words and mention the source numbers like [1]. "
                    "This is general education, not personalised financial advice."
                ),
            },
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]
    )
    return {"route": "knowledge", "answer": answer, "sql": None, "rows": None, "sources": sources}


def ask(db: Session, user: User, question: str) -> dict:
    route = route_question(question)
    if route == "data":
        result = text_to_sql.answer_data_question(db, user, question)
    else:
        result = answer_knowledge_question(question)

    db.add(
        ChatHistory(
            user_id=user.id,
            question=question,
            route=result["route"],
            answer=result["answer"],
            sql_query=result.get("sql"),
        )
    )
    db.commit()
    return result


def get_history(db: Session, user: User, limit: int = 20) -> list[ChatHistory]:
    return (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == user.id)
        .order_by(ChatHistory.id.desc())
        .limit(limit)
        .all()
    )
