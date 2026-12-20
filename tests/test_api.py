"""End-to-end test of the REST API (register -> data -> dashboard -> advisor -> AI assistant)."""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rag import llm


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def headers(client):
    r = client.post("/api/auth/register", json={
        "name": "Test", "email": "Test@Example.com", "password": "secret123", "age": 25, "risk_profile": "HIGH"})
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_auth_rules(client, headers):
    assert client.get("/api/income").status_code == 401
    dup = client.post("/api/auth/register", json={
        "name": "T", "email": "test@example.com", "password": "secret123", "age": 25})
    assert dup.status_code == 409
    assert client.post("/api/auth/login", json={"email": "test@example.com", "password": "wrong"}).status_code == 401
    ok = client.post("/api/auth/login", json={"email": "TEST@example.com", "password": "secret123"})
    assert ok.status_code == 200


def test_data_flow_dashboard_and_advisor(client, headers):
    today = date.today().isoformat()
    assert client.post("/api/income", headers=headers,
                       json={"source": "Salary", "amount": 50000, "income_date": today}).status_code == 201
    assert client.post("/api/expense", headers=headers,
                       json={"category": "Food", "amount": 10000, "expense_date": today}).status_code == 201
    assert client.post("/api/expense", headers=headers,
                       json={"category": "Rent", "amount": -5, "expense_date": today}).status_code == 422
    client.post("/api/investment", headers=headers, json={
        "name": "Index", "asset_type": "EQUITY", "amount_invested": 1000, "current_value": 1100,
        "start_date": "2024-01-01"})
    client.post("/api/goals", headers=headers, json={
        "name": "Laptop", "target_amount": 1000, "current_amount": 250, "target_date": "2030-01-01"})

    d = client.get("/api/dashboard", headers=headers).json()
    assert d["total_income"] == 50000 and d["net_savings"] == 40000
    assert d["return_percent"] == 10.0
    assert d["goals"][0]["progress_percent"] == 25.0
    assert client.get("/api/expense/by-category", headers=headers).json()[0]["category"] == "Food"

    a = client.get("/api/advisor/suggestion", headers=headers).json()
    # age 25 -> 75, HIGH +10 -> 85, clamped to 80; remaining 20 -> 12 debt, 5 gold, 3 cash
    assert a["allocation_percent"] == {"equity": 80, "debt": 12, "gold": 5, "cash": 3}
    assert a["emergency_fund_target"] == 60000
    assert a["monthly_surplus"] == 40000


def test_calculators(client, headers):
    r = client.post("/api/calculator/lump-sum", headers=headers,
                    json={"principal": 1000, "annual_rate_percent": 10, "years": 1})
    assert r.json()["future_value"] == 1100.0
    assert client.post("/api/calculator/sip", headers=headers,
                       json={"monthly_amount": 1000, "annual_rate_percent": 12, "years": 1}).status_code == 200


def test_knowledge_route_without_llm_returns_sources(client, headers):
    r = client.post("/api/assistant/ask", headers=headers, json={"question": "What is a SIP and rupee cost averaging?"})
    body = r.json()
    assert r.status_code == 200 and body["route"] == "knowledge"
    assert body["sources"][0]["source"] == "sip_and_lumpsum"


def test_data_route_without_llm_gives_clear_error(client, headers):
    r = client.post("/api/assistant/ask", headers=headers, json={"question": "How much did I spend on food?"})
    assert r.status_code == 503


def test_data_route_with_fake_llm_runs_sql_and_is_user_scoped(client, headers, monkeypatch):
    def fake_chat(messages, temperature=0.2, max_tokens=1024):
        system = messages[0]["content"]
        if system.startswith("Classify"):
            return "DATA"
        if system.startswith("You convert"):
            return "```sql\nSELECT SUM(amount) AS total FROM expenses WHERE user_id = :user_id AND LOWER(category) LIKE '%food%'\n```"
        return "You spent Rs 10000 on food."

    monkeypatch.setattr(llm, "is_configured", lambda: True)
    monkeypatch.setattr(llm, "chat", fake_chat)
    r = client.post("/api/assistant/ask", headers=headers, json={"question": "How much did I spend on food?"})
    body = r.json()
    assert r.status_code == 200 and body["route"] == "data"
    assert body["rows"] == [{"total": 10000.0}]

    # a second user must not see the first user's food spending
    t2 = client.post("/api/auth/register", json={
        "name": "Other", "email": "other@example.com", "password": "secret123", "age": 30}).json()["access_token"]
    r2 = client.post("/api/assistant/ask", headers={"Authorization": f"Bearer {t2}"},
                     json={"question": "How much did I spend on food?"})
    assert r2.json()["rows"] == [{"total": None}]

    hist = client.get("/api/assistant/history", headers=headers).json()
    assert any(h["route"] == "data" and "SELECT" in h["sql"] for h in hist)


def test_unsafe_sql_from_llm_is_blocked(client, headers, monkeypatch):
    def evil_chat(messages, temperature=0.2, max_tokens=1024):
        if messages[0]["content"].startswith("Classify"):
            return "DATA"
        return "DROP TABLE expenses"

    monkeypatch.setattr(llm, "is_configured", lambda: True)
    monkeypatch.setattr(llm, "chat", evil_chat)
    r = client.post("/api/assistant/ask", headers=headers, json={"question": "my expenses"})
    assert r.status_code == 200 and "couldn't" in r.json()["answer"]
    assert client.get("/api/expense", headers=headers).status_code == 200  # table still exists
