"""SmartNivesh - Streamlit front end.

It talks to the SAME service layer as the FastAPI backend (app/services, app/rag),
so there is one set of business logic and two ways to reach it: this UI and the REST API.
Run locally with:  streamlit run streamlit_app.py
"""
from datetime import date

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from app.database import SessionLocal, init_db
from app.models import User
from app.rag import assistant
from app.schemas import (ExpenseIn, ExpenseOut, GoalIn, GoalOut, IncomeIn, IncomeOut,
                         InvestmentIn, InvestmentOut, RegisterRequest)
from app.services import advisor_service, auth_service, calculator_service, demo_data
from app.services import finance_service as finance
from app.services.errors import AppError

st.set_page_config(page_title="SmartNivesh", page_icon="💰", layout="wide")


@st.cache_resource
def setup_database() -> bool:
    init_db()
    return True


def show_error(exc: Exception) -> None:
    if isinstance(exc, ValidationError):
        st.error("; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()))
    elif isinstance(exc, AppError):
        st.error(exc.message)
    else:
        st.error(f"Something went wrong: {exc}")


def to_df(rows, schema) -> pd.DataFrame:
    return pd.DataFrame([schema.model_validate(r).model_dump() for r in rows])


def money(x: float) -> str:
    return f"₹{x:,.0f}"


# ------------------------------------------------------------------ sidebar / auth
def sidebar(db, user):
    with st.sidebar:
        st.header("💰 SmartNivesh")
        if user:
            st.write(f"Logged in as **{user.name}**")
            st.caption(f"Age {user.age} · Risk profile: {user.risk_profile}")
            if st.button("Load sample data (demo)"):
                try:
                    demo_data.seed_sample_data(db, user)
                    st.success("Sample data added.")
                    st.rerun()
                except AppError as exc:
                    show_error(exc)
            if st.button("Log out"):
                st.session_state.clear()
                st.rerun()
            return

        login_tab, register_tab = st.tabs(["Login", "Register"])
        with login_tab, st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                try:
                    st.session_state["user_id"] = auth_service.authenticate(db, email, password).id
                    st.rerun()
                except Exception as exc:
                    show_error(exc)
        with register_tab, st.form("register_form"):
            name = st.text_input("Name")
            email = st.text_input("Email", key="reg_email")
            password = st.text_input("Password (6-64 characters)", type="password", key="reg_pw")
            age = st.number_input("Age", min_value=18, max_value=100, value=21)
            risk = st.selectbox("Risk profile", ["LOW", "MEDIUM", "HIGH"], index=1)
            if st.form_submit_button("Create account"):
                try:
                    data = RegisterRequest(name=name, email=email, password=password, age=int(age), risk_profile=risk)
                    st.session_state["user_id"] = auth_service.register_user(db, data).id
                    st.rerun()
                except Exception as exc:
                    show_error(exc)


# ------------------------------------------------------------------ tabs
def dashboard_tab(db, user):
    d = finance.dashboard(db, user)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total income", money(d["total_income"]))
    c2.metric("Total expenses", money(d["total_expense"]))
    c3.metric("Net savings", money(d["net_savings"]))
    c4.metric("Portfolio value", money(d["current_value"]),
              f"{d['return_percent']}% ({money(d['profit_loss'])})" if d["total_invested"] else None)

    left, right = st.columns(2)
    with left:
        st.subheader("Expenses by category")
        by_cat = finance.expenses_by_category(db, user)
        if by_cat:
            st.bar_chart(pd.DataFrame(by_cat).set_index("category"))
        else:
            st.info("No expenses yet.")
    with right:
        st.subheader("Investments")
        if d["investments"]:
            st.dataframe(pd.DataFrame(d["investments"]), hide_index=True, width="stretch")
        else:
            st.info("No investments yet.")

    st.subheader("Goals")
    if d["goals"]:
        for g in d["goals"]:
            st.write(f"**{g['name']}** - {money(g['current_amount'])} of {money(g['target_amount'])} "
                     f"(target {g['target_date']})")
            st.progress(g["progress_percent"] / 100)
    else:
        st.info("No goals yet.")


def income_tab(db, user):
    with st.form("income_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        source = c1.text_input("Source", placeholder="Salary")
        amount = c2.number_input("Amount (₹)", min_value=0.0, step=500.0)
        when = c3.date_input("Date", value=date.today())
        note = st.text_input("Note (optional)")
        if st.form_submit_button("Add income"):
            try:
                finance.add_income(db, user, IncomeIn(source=source, amount=amount, income_date=when, note=note or None))
                st.success("Income added.")
            except Exception as exc:
                show_error(exc)
    rows = finance.list_incomes(db, user)
    if rows:
        st.dataframe(to_df(rows, IncomeOut), hide_index=True, width="stretch")


def expense_tab(db, user):
    with st.form("expense_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        category = c1.text_input("Category", placeholder="Food")
        amount = c2.number_input("Amount (₹)", min_value=0.0, step=100.0)
        when = c3.date_input("Date", value=date.today())
        desc = st.text_input("Description (optional)")
        if st.form_submit_button("Add expense"):
            try:
                finance.add_expense(db, user, ExpenseIn(category=category, amount=amount, expense_date=when,
                                                        description=desc or None))
                st.success("Expense added.")
            except Exception as exc:
                show_error(exc)
    rows = finance.list_expenses(db, user)
    if rows:
        st.dataframe(to_df(rows, ExpenseOut), hide_index=True, width="stretch")


def investment_tab(db, user):
    with st.form("investment_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Name", placeholder="Nifty 50 Index Fund")
        asset_type = c2.selectbox("Asset type", ["EQUITY", "DEBT", "GOLD", "CASH", "OTHER"])
        c3, c4, c5 = st.columns(3)
        invested = c3.number_input("Amount invested (₹)", min_value=0.0, step=1000.0)
        current = c4.number_input("Current value (₹)", min_value=0.0, step=1000.0)
        start = c5.date_input("Start date", value=date.today())
        if st.form_submit_button("Add investment"):
            try:
                finance.add_investment(db, user, InvestmentIn(name=name, asset_type=asset_type,
                                                              amount_invested=invested, current_value=current,
                                                              start_date=start))
                st.success("Investment added.")
            except Exception as exc:
                show_error(exc)
    rows = finance.list_investments(db, user)
    if rows:
        st.dataframe(to_df(rows, InvestmentOut), hide_index=True, width="stretch")


def goal_tab(db, user):
    with st.form("goal_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        name = c1.text_input("Goal", placeholder="Emergency fund")
        target = c2.number_input("Target (₹)", min_value=0.0, step=5000.0)
        saved = c3.number_input("Saved so far (₹)", min_value=0.0, step=1000.0)
        when = c4.date_input("Target date", value=date.today())
        if st.form_submit_button("Add goal"):
            try:
                finance.add_goal(db, user, GoalIn(name=name, target_amount=target, current_amount=saved,
                                                  target_date=when))
                st.success("Goal added.")
            except Exception as exc:
                show_error(exc)
    rows = finance.list_goals(db, user)
    if rows:
        st.dataframe(to_df(rows, GoalOut), hide_index=True, width="stretch")


def calculator_tab():
    left, right = st.columns(2)
    with left:
        st.subheader("SIP calculator")
        monthly = st.number_input("Monthly investment (₹)", min_value=100.0, value=5000.0, step=500.0)
        rate = st.number_input("Expected yearly return (%)", min_value=0.0, max_value=100.0, value=12.0, key="sip_r")
        years = st.number_input("Years", min_value=1.0, max_value=60.0, value=10.0, key="sip_y")
        r = calculator_service.sip(monthly, rate, years)
        st.metric("Future value", money(r["future_value"]))
        st.write(f"Invested: {money(r['invested'])} · Gain: {money(r['gain'])}")
    with right:
        st.subheader("Lump sum calculator")
        principal = st.number_input("Amount (₹)", min_value=1000.0, value=100000.0, step=5000.0)
        rate2 = st.number_input("Expected yearly return (%)", min_value=0.0, max_value=100.0, value=12.0, key="ls_r")
        years2 = st.number_input("Years", min_value=1.0, max_value=60.0, value=10.0, key="ls_y")
        r2 = calculator_service.lump_sum(principal, rate2, years2)
        st.metric("Future value", money(r2["future_value"]))
        st.write(f"Invested: {money(r2['invested'])} · Gain: {money(r2['gain'])}")
    st.caption("Projections assume a constant return. Real market returns vary and are not guaranteed.")


def advisor_tab(db, user):
    s = advisor_service.get_suggestion(db, user)
    c1, c2, c3 = st.columns(3)
    c1.metric("Avg monthly income", money(s["monthly_income"]))
    c2.metric("Avg monthly expenses", money(s["monthly_expense"]))
    c3.metric("Monthly surplus", money(s["monthly_surplus"]))
    st.metric("Emergency fund target (6 months of expenses)", money(s["emergency_fund_target"]))

    st.subheader("Suggested allocation")
    alloc = pd.DataFrame({"percent": s["allocation_percent"], "amount (₹)": s["allocation_amount"]})
    st.dataframe(alloc, width="stretch")
    st.bar_chart(alloc[["percent"]])
    st.subheader("Why these numbers?")
    for line in s["reasoning"]:
        st.write("• " + line)
    st.caption("Rule-based and educational, not professional financial advice.")


def assistant_tab(db, user):
    st.subheader("Ask SmartNivesh AI")
    st.caption("Ask about **your data** (\"How much did I spend on food last month?\") — answered with "
               "Text-to-SQL — or about **finance concepts** (\"What is a SIP?\") — answered with RAG.")
    chat = st.session_state.setdefault("chat", [])

    with st.form("ask_form", clear_on_submit=True):
        question = st.text_input("Your question")
        submitted = st.form_submit_button("Ask")
    if submitted and question.strip():
        with st.spinner("Thinking... (the first question loads the embedding model, so it can take a minute)"):
            try:
                result = assistant.ask(db, user, question.strip())
                chat.insert(0, {"question": question.strip(), **result})
            except Exception as exc:
                show_error(exc)

    for item in chat:
        with st.chat_message("user"):
            st.write(item["question"])
        with st.chat_message("assistant"):
            st.write(item["answer"])
            label = "Text-to-SQL" if item["route"] == "data" else "RAG"
            with st.expander(f"How this was answered ({label})"):
                if item.get("sql"):
                    st.code(item["sql"], language="sql")
                    if item.get("rows"):
                        st.dataframe(pd.DataFrame(item["rows"]), hide_index=True)
                for s in item.get("sources") or []:
                    st.markdown(f"**{s['source']}** (similarity {s['score']})")
                    st.caption(s["text"])


# ------------------------------------------------------------------ main
def main(db):
    setup_database()
    user = db.get(User, st.session_state["user_id"]) if st.session_state.get("user_id") else None
    sidebar(db, user)

    st.title("SmartNivesh")
    st.caption("Personal finance & investment platform with an AI assistant (RAG + Text-to-SQL)")
    if not user:
        st.info("Log in or create an account from the sidebar. After signing up, use **Load sample data** to explore.")
        return

    tabs = st.tabs(["Dashboard", "Income", "Expenses", "Investments", "Goals",
                    "Calculators", "Advisor", "AI Assistant"])
    with tabs[0]:
        dashboard_tab(db, user)
    with tabs[1]:
        income_tab(db, user)
    with tabs[2]:
        expense_tab(db, user)
    with tabs[3]:
        investment_tab(db, user)
    with tabs[4]:
        goal_tab(db, user)
    with tabs[5]:
        calculator_tab()
    with tabs[6]:
        advisor_tab(db, user)
    with tabs[7]:
        assistant_tab(db, user)


with SessionLocal() as session:
    main(session)
