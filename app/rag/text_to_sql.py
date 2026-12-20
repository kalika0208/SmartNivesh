"""Questions about YOUR OWN data: the LLM writes SQL, we validate it, run it, then explain the result.

The LLM never touches the database directly. Safety layers:
  1. The prompt tells it to write one read-only SELECT filtered by :user_id.
  2. validate_sql() rejects anything that is not a single, safe SELECT on our four tables.
  3. user_id is passed as a bind parameter by us, so the model cannot choose whose data to read.
"""
import json
import re
from datetime import date, timedelta

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import User
from app.rag import llm
from app.services.errors import AppError

ALLOWED_TABLES = {"incomes", "expenses", "investments", "goals"}
FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|attach|pragma|grant|revoke|replace|union|into)\b",
    re.IGNORECASE,
)
MAX_ROWS = 50

SCHEMA = """Tables (dates are stored as 'YYYY-MM-DD'):
incomes(id, user_id, source, amount, income_date, note)
expenses(id, user_id, category, amount, expense_date, description)
investments(id, user_id, name, asset_type, amount_invested, current_value, start_date)
goals(id, user_id, name, target_amount, current_amount, target_date)
asset_type is one of EQUITY, DEBT, GOLD, CASH, OTHER. All money is in Indian rupees."""


def last_month_range(today: date) -> tuple[date, date]:
    first_this_month = today.replace(day=1)
    last_day_prev = first_this_month - timedelta(days=1)
    return last_day_prev.replace(day=1), last_day_prev


def build_system_prompt(today: date) -> str:
    start, end = last_month_range(today)
    return f"""You convert questions into ONE read-only SQL SELECT query.

{SCHEMA}

Rules:
- Return ONLY the SQL. No explanation, no markdown, no semicolon.
- Use only the tables and columns above.
- EVERY table you use must be filtered with: user_id = :user_id   (write :user_id exactly like that).
- Today is {today.isoformat()}. For date ranges write literal dates like '2026-01-31'. Do not use date functions.
- Match text loosely, e.g. LOWER(category) LIKE '%food%'.
- Add LIMIT {MAX_ROWS} to queries that list rows.

Example question: How much did I spend on food last month?
Example SQL: SELECT SUM(amount) AS total_spent FROM expenses WHERE user_id = :user_id AND LOWER(category) LIKE '%food%' AND expense_date >= '{start.isoformat()}' AND expense_date <= '{end.isoformat()}'"""


def clean_sql(raw: str) -> str:
    sql = re.sub(r"```(?:sql)?", "", raw, flags=re.IGNORECASE).strip()
    return sql.rstrip(";").strip()


def validate_sql(sql: str) -> str:
    """Raise AppError unless `sql` is a single safe SELECT on our own tables."""
    if not sql.lower().startswith("select"):
        raise AppError("Only SELECT queries are allowed.")
    if ";" in sql or "--" in sql or "/*" in sql:
        raise AppError("Multiple statements or comments are not allowed.")
    if FORBIDDEN.search(sql):
        raise AppError("The query contains a forbidden keyword.")

    tables = re.findall(r"\b(?:from|join)\s+([a-zA-Z_]+)", sql, flags=re.IGNORECASE)
    if not tables:
        raise AppError("The query does not read from any table.")
    if any(t.lower() not in ALLOWED_TABLES for t in tables):
        raise AppError("The query uses a table that is not allowed.")
    if sql.count(":user_id") < len(tables):
        raise AppError("Every table must be filtered by :user_id.")
    return sql


def run_query(db: Session, sql: str, user_id: int) -> list[dict]:
    result = db.execute(text(sql), {"user_id": user_id}).mappings().all()
    return [dict(row) for row in result][:MAX_ROWS]


def answer_data_question(db: Session, user: User, question: str) -> dict:
    messages = [
        {"role": "system", "content": build_system_prompt(date.today())},
        {"role": "user", "content": question},
    ]
    sql, rows = None, None
    for _ in range(2):  # one retry: show the model its own error and let it fix the query
        raw = llm.chat(messages, temperature=0)
        try:
            sql = validate_sql(clean_sql(raw))
            rows = run_query(db, sql, user.id)
            break
        except (AppError, SQLAlchemyError) as exc:
            db.rollback()
            error = exc.message if isinstance(exc, AppError) else str(exc)[:200]
            sql, rows = None, None
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"That query failed: {error}. Return a corrected SQL SELECT only."},
            ]

    if rows is None:
        return {
            "route": "data",
            "answer": "Sorry, I couldn't turn that into a safe database query. Try rephrasing the question.",
            "sql": None,
            "rows": None,
            "sources": None,
        }

    answer = llm.chat(
        [
            {
                "role": "system",
                "content": (
                    "You are a helpful personal-finance assistant. Using ONLY the query result provided, "
                    "answer the user's question in 1-3 short sentences. Write money as Rs (rupees). "
                    "If the result is empty or null, say no matching records were found."
                ),
            },
            {"role": "user", "content": f"Question: {question}\nQuery result (JSON): {json.dumps(rows, default=str)}"},
        ],
        temperature=0.2,
    )
    return {"route": "data", "answer": answer, "sql": sql, "rows": rows, "sources": None}
