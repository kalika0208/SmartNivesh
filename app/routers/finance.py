from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (ExpenseIn, ExpenseOut, GoalIn, GoalOut, IncomeIn, IncomeOut, InvestmentIn, InvestmentOut)
from app.services import finance_service as svc

router = APIRouter(prefix="/api", tags=["Finance"])


@router.get("/income", response_model=list[IncomeOut])
def get_incomes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.list_incomes(db, user)


@router.post("/income", response_model=IncomeOut, status_code=201)
def create_income(data: IncomeIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.add_income(db, user, data)


@router.get("/expense", response_model=list[ExpenseOut])
def get_expenses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.list_expenses(db, user)


@router.post("/expense", response_model=ExpenseOut, status_code=201)
def create_expense(data: ExpenseIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.add_expense(db, user, data)


@router.get("/expense/by-category")
def get_expenses_by_category(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.expenses_by_category(db, user)


@router.get("/investment", response_model=list[InvestmentOut])
def get_investments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.list_investments(db, user)


@router.post("/investment", response_model=InvestmentOut, status_code=201)
def create_investment(data: InvestmentIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.add_investment(db, user, data)


@router.get("/goals", response_model=list[GoalOut])
def get_goals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.list_goals(db, user)


@router.post("/goals", response_model=GoalOut, status_code=201)
def create_goal(data: GoalIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.add_goal(db, user, data)


@router.get("/dashboard")
def get_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.dashboard(db, user)
