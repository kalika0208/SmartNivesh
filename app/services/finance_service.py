"""Income / expense / investment / goal logic + the dashboard maths."""
from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Expense, Goal, Income, Investment, User


def _add(db: Session, model, user: User, data):
    row = model(user_id=user.id, **data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def add_income(db: Session, user: User, data) -> Income:
    return _add(db, Income, user, data)


def add_expense(db: Session, user: User, data) -> Expense:
    return _add(db, Expense, user, data)


def add_investment(db: Session, user: User, data) -> Investment:
    return _add(db, Investment, user, data)


def add_goal(db: Session, user: User, data) -> Goal:
    return _add(db, Goal, user, data)


def list_incomes(db: Session, user: User) -> list[Income]:
    return db.query(Income).filter(Income.user_id == user.id).order_by(Income.income_date.desc()).all()


def list_expenses(db: Session, user: User) -> list[Expense]:
    return db.query(Expense).filter(Expense.user_id == user.id).order_by(Expense.expense_date.desc()).all()


def list_investments(db: Session, user: User) -> list[Investment]:
    return db.query(Investment).filter(Investment.user_id == user.id).order_by(Investment.start_date.desc()).all()


def list_goals(db: Session, user: User) -> list[Goal]:
    return db.query(Goal).filter(Goal.user_id == user.id).order_by(Goal.target_date).all()


def expenses_by_category(db: Session, user: User) -> list[dict]:
    rows = (
        db.query(Expense.category, func.sum(Expense.amount))
        .filter(Expense.user_id == user.id)
        .group_by(Expense.category)
        .all()
    )
    result = [{"category": c, "total": round(float(t), 2)} for c, t in rows]
    return sorted(result, key=lambda r: r["total"], reverse=True)


def cagr_percent(invested: float, current: float, start: date) -> float | None:
    """CAGR = (current / invested) ^ (1 / years) - 1. Not meaningful for < 3 months."""
    years = (date.today() - start).days / 365.25
    if invested <= 0 or years < 0.25:
        return None
    return round(((current / invested) ** (1 / years) - 1) * 100, 2)


def dashboard(db: Session, user: User) -> dict:
    total_income = sum(i.amount for i in list_incomes(db, user))
    total_expense = sum(e.amount for e in list_expenses(db, user))
    investments = list_investments(db, user)
    total_invested = sum(i.amount_invested for i in investments)
    current_value = sum(i.current_value for i in investments)
    profit_loss = current_value - total_invested

    return {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_savings": round(total_income - total_expense, 2),
        "total_invested": round(total_invested, 2),
        "current_value": round(current_value, 2),
        "profit_loss": round(profit_loss, 2),
        "return_percent": round(profit_loss / total_invested * 100, 2) if total_invested else 0.0,
        "investments": [
            {
                "name": i.name,
                "asset_type": i.asset_type,
                "invested": i.amount_invested,
                "current_value": i.current_value,
                "profit_loss": round(i.current_value - i.amount_invested, 2),
                "cagr_percent": cagr_percent(i.amount_invested, i.current_value, i.start_date),
            }
            for i in investments
        ],
        "goals": [
            {
                "name": g.name,
                "target_amount": g.target_amount,
                "current_amount": g.current_amount,
                "progress_percent": round(min(g.current_amount / g.target_amount * 100, 100), 1),
                "target_date": g.target_date.isoformat(),
            }
            for g in list_goals(db, user)
        ],
    }
