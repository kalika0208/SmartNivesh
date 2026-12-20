"""Sample data so a recruiter (or you) can try the app without typing everything in."""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import Expense, Goal, Income, Investment, User
from app.services.errors import AppError


def _month_start(today: date, months_back: int) -> date:
    year, month = today.year, today.month - months_back
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, 1)


def seed_sample_data(db: Session, user: User) -> None:
    if db.query(Expense).filter(Expense.user_id == user.id).first():
        raise AppError("You already have data - sample data is only for empty accounts.")

    today = date.today()
    spending = [  # (day of month, category, amount, description)
        (2, "Rent", 15000, "Monthly rent"),
        (4, "Food", 2200, "Groceries"),
        (9, "Transport", 900, "Metro and cab"),
        (13, "Food", 1800, "Eating out"),
        (17, "Entertainment", 1200, "Movies"),
        (21, "Shopping", 2500, "Clothes"),
        (25, "Food", 1500, "Groceries"),
    ]
    for back in range(3):
        start = _month_start(today, back)
        day_cap = today.day if back == 0 else 28
        db.add(Income(user_id=user.id, source="Salary", amount=45000, income_date=start, note="Monthly salary"))
        for day, category, amount, desc in spending:
            d = start.replace(day=min(day, day_cap))
            db.add(Expense(user_id=user.id, category=category, amount=amount, expense_date=d, description=desc))

    db.add(Investment(user_id=user.id, name="Nifty 50 Index Fund", asset_type="EQUITY",
                      amount_invested=50000, current_value=56500, start_date=today - timedelta(days=420)))
    db.add(Investment(user_id=user.id, name="Short Duration Debt Fund", asset_type="DEBT",
                      amount_invested=20000, current_value=21300, start_date=today - timedelta(days=500)))
    db.add(Investment(user_id=user.id, name="Gold ETF", asset_type="GOLD",
                      amount_invested=15000, current_value=18200, start_date=today - timedelta(days=700)))
    db.add(Goal(user_id=user.id, name="Emergency fund", target_amount=180000, current_amount=45000,
                target_date=today + timedelta(days=365)))
    db.add(Goal(user_id=user.id, name="New laptop", target_amount=80000, current_amount=20000,
                target_date=today + timedelta(days=200)))
    db.commit()
