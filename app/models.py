"""Database tables (the 'Repository' data model)."""
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    risk_profile = Column(String(10), nullable=False, default="MEDIUM")  # LOW / MEDIUM / HIGH
    created_at = Column(DateTime, server_default=func.now())


class Income(Base):
    __tablename__ = "incomes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    source = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False)
    income_date = Column(Date, nullable=False)
    note = Column(String(255))


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    category = Column(String(50), nullable=False)
    amount = Column(Float, nullable=False)
    expense_date = Column(Date, nullable=False)
    description = Column(String(255))


class Investment(Base):
    __tablename__ = "investments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(100), nullable=False)
    asset_type = Column(String(20), nullable=False)  # EQUITY / DEBT / GOLD / CASH / OTHER
    amount_invested = Column(Float, nullable=False)
    current_value = Column(Float, nullable=False)
    start_date = Column(Date, nullable=False)


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(100), nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, nullable=False, default=0)
    target_date = Column(Date, nullable=False)


class ChatHistory(Base):
    """Every question asked to the AI assistant, which route answered it, and the SQL used."""

    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    question = Column(Text, nullable=False)
    route = Column(String(20), nullable=False)  # "data" or "knowledge"
    answer = Column(Text, nullable=False)
    sql_query = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
