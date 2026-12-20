"""Request/response shapes (Pydantic). FastAPI uses these for validation and Swagger docs."""
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


# ---------- auth ----------
class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=255)
    password: str = Field(min_length=6, max_length=64)
    age: int = Field(ge=18, le=100)
    risk_profile: Literal["LOW", "MEDIUM", "HIGH"] = "MEDIUM"


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- finance records ----------
class IncomeIn(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    amount: float = Field(gt=0)
    income_date: date
    note: Optional[str] = Field(default=None, max_length=255)


class IncomeOut(IncomeIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ExpenseIn(BaseModel):
    category: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0)
    expense_date: date
    description: Optional[str] = Field(default=None, max_length=255)


class ExpenseOut(ExpenseIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class InvestmentIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    asset_type: Literal["EQUITY", "DEBT", "GOLD", "CASH", "OTHER"]
    amount_invested: float = Field(gt=0)
    current_value: float = Field(ge=0)
    start_date: date


class InvestmentOut(InvestmentIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class GoalIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0, ge=0)
    target_date: date


class GoalOut(GoalIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ---------- calculators ----------
class LumpSumRequest(BaseModel):
    principal: float = Field(gt=0)
    annual_rate_percent: float = Field(ge=0, le=100)
    years: float = Field(gt=0, le=60)


class SipRequest(BaseModel):
    monthly_amount: float = Field(gt=0)
    annual_rate_percent: float = Field(ge=0, le=100)
    years: float = Field(gt=0, le=60)


# ---------- assistant ----------
class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
