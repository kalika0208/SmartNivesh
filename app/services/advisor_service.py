"""Rule-based financial advisor. NOT a machine-learning model: every number can be explained.

Rule 1: Emergency fund = 6 months of expenses.
Rule 2: Equity % = 100 - age, nudged by risk profile (LOW -10, HIGH +10), kept between 20 and 80.
Rule 3: The remaining % is split: 60% debt, 25% gold, 15% cash.
"""
from sqlalchemy.orm import Session

from app.models import User
from app.services import finance_service

RISK_ADJUSTMENT = {"LOW": -10, "MEDIUM": 0, "HIGH": 10}


def _monthly_average(pairs: list[tuple]) -> float:
    """pairs = [(date, amount), ...] -> average total per calendar month that has data."""
    if not pairs:
        return 0.0
    months = {(d.year, d.month) for d, _ in pairs}
    return sum(a for _, a in pairs) / len(months)


def get_suggestion(db: Session, user: User) -> dict:
    monthly_income = _monthly_average([(i.income_date, i.amount) for i in finance_service.list_incomes(db, user)])
    monthly_expense = _monthly_average([(e.expense_date, e.amount) for e in finance_service.list_expenses(db, user)])
    surplus = max(0.0, monthly_income - monthly_expense)

    equity = 100 - user.age + RISK_ADJUSTMENT[user.risk_profile]
    equity = max(20, min(80, equity))
    remaining = 100 - equity
    debt = round(remaining * 0.60)
    gold = round(remaining * 0.25)
    cash = remaining - debt - gold
    allocation = {"equity": equity, "debt": debt, "gold": gold, "cash": cash}

    reasoning = [
        f"Emergency fund target = 6 x your average monthly expense (Rs {monthly_expense:,.0f}) = Rs {6 * monthly_expense:,.0f}.",
        f"Equity = 100 - age ({user.age}) = {100 - user.age}%, adjusted by your {user.risk_profile} risk profile "
        f"({RISK_ADJUSTMENT[user.risk_profile]:+d}), kept between 20% and 80% -> {equity}%.",
        f"The remaining {remaining}% is split 60/25/15 into debt, gold and cash.",
    ]
    if surplus == 0:
        reasoning.append("Your expenses are at or above your income, so there is no monthly surplus to invest yet.")

    return {
        "monthly_income": round(monthly_income, 2),
        "monthly_expense": round(monthly_expense, 2),
        "monthly_surplus": round(surplus, 2),
        "emergency_fund_target": round(6 * monthly_expense, 2),
        "allocation_percent": allocation,
        "allocation_amount": {k: round(surplus * v / 100, 2) for k, v in allocation.items()},
        "reasoning": reasoning,
    }
