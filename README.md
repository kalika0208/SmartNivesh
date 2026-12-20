# SmartNivesh — Personal Finance Platform with an AI Assistant (RAG + Text-to-SQL)

Track income, expenses, investments and goals, get a rule-based asset-allocation suggestion, and ask an AI assistant questions about **your own data** or about **finance concepts**.

Built with **Python, FastAPI, SQLAlchemy (SQLite / PostgreSQL), PyTorch + Hugging Face Transformers, Streamlit**.

> v2 is a full rewrite of the original Java 21 / Spring Boot version (kept in git under the tag `java-version`).

## Architecture

```
 Streamlit UI  ─┐                              ┌─ Auth (JWT, bcrypt)
                ├──►  Service layer  ──────────┼─ Finance CRUD, dashboard, CAGR
 FastAPI REST  ─┘     (app/services)           ├─ SIP / lump-sum calculators
 (Swagger /docs)                               └─ Rule-based advisor
                              │
                              ▼
                     SQLAlchemy  ──►  SQLite (local) / PostgreSQL (production)

 AI assistant (app/rag)
   question ─► router ─┬─ "my data" ─► LLM writes SQL ─► validator ─► run on DB ─► LLM explains
                       └─ "concepts" ─► embed question (PyTorch) ─► top-3 chunks ─► LLM answers from them
```

## The AI assistant

| Route | Example | How it works |
|---|---|---|
| **Text-to-SQL** | "How much did I spend on food last month?" | The LLM writes one SELECT, `validate_sql()` checks it (single SELECT, allowed tables only, filtered by `:user_id`), we run it with the logged-in user's id, then the LLM explains the rows. One automatic retry feeds SQL errors back to the model. |
| **RAG** | "What is a SIP?" | Markdown files in `knowledge_base/` are chunked (with overlap), embedded with `all-MiniLM-L6-v2` using hand-written PyTorch mean pooling, searched by cosine similarity (NumPy), and the top 3 chunks are given to the LLM as context. Sources are shown in the UI. |

Every question is stored in the `chat_history` table, together with the route and the SQL used.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # Windows: copy .env.example .env   (then add your LLM_API_KEY)

streamlit run streamlit_app.py     # the web app
uvicorn app.main:app --reload      # the REST API, Swagger UI at http://localhost:8000/docs
pytest                             # tests
```

Without `LLM_API_KEY` everything works except Text-to-SQL; concept questions show the retrieved passages instead of an LLM answer.
The first AI question downloads the embedding model (about 90 MB) once.

## REST API

| Endpoint | Method | Auth | Purpose |
|---|---|---|---|
| `/api/auth/register`, `/api/auth/login` | POST | No | Create account / login, returns JWT |
| `/api/income`, `/api/expense`, `/api/investment`, `/api/goals` | GET, POST | Yes | Manage records |
| `/api/expense/by-category` | GET | Yes | Expenses grouped by category |
| `/api/calculator/lump-sum`, `/api/calculator/sip` | POST | Yes | Future-value calculators |
| `/api/dashboard` | GET | Yes | Totals, profit/loss, CAGR, goal progress |
| `/api/advisor/suggestion` | GET | Yes | Rule-based allocation (100 − age, risk-adjusted, 6-month emergency fund) |
| `/api/assistant/ask`, `/api/assistant/history` | POST, GET | Yes | AI assistant |

## Project structure

```
app/
  main.py, config.py, database.py, models.py, schemas.py, security.py, deps.py
  routers/     -> FastAPI endpoints (thin, no business logic)
  services/    -> business logic (auth, finance, calculators, advisor, demo data)
  rag/         -> loader (chunking), embeddings (PyTorch), vector_store, llm, text_to_sql, assistant (router)
knowledge_base/  -> markdown documents the RAG assistant answers from
streamlit_app.py -> web UI
tests/           -> pytest (calculators, SQL guard, chunking, full API flow)
```

## Deploy (free, no expiry)

1. **Database** – create a free project on [Neon](https://neon.com), copy the connection string.
2. **LLM key** – create a free API key on [Groq](https://console.groq.com) (model names change, so check the current list and set `LLM_MODEL`).
3. **App** – on [Streamlit Community Cloud](https://share.streamlit.io) choose *Create app* → this repo → branch `main` → main file `streamlit_app.py` → Advanced settings → Python 3.11 → paste secrets:

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
JWT_SECRET = "a-long-random-string"
LLM_API_KEY = "your-key"
LLM_MODEL = "openai/gpt-oss-20b"
LLM_REASONING_EFFORT = "low"
```

Apps on Streamlit Community Cloud sleep after 12 hours without visitors and wake up with one click.

## Resume description

> **SmartNivesh — Personal Finance Platform with AI Assistant** (Python, FastAPI, SQLAlchemy, PostgreSQL, PyTorch, Streamlit)
> Rebuilt a Java/Spring Boot finance app in Python with a layered FastAPI backend, JWT authentication and Swagger docs. Added an AI assistant combining Retrieval-Augmented Generation (PyTorch sentence embeddings, cosine-similarity search over a finance knowledge base) with a validated Text-to-SQL route that answers questions about a user's own transactions. Implemented SIP/lump-sum calculators, CAGR and a rule-based asset-allocation advisor; covered core logic and the API with pytest; deployed on Streamlit Cloud with Neon PostgreSQL.

*Educational project. Not professional financial advice.*
