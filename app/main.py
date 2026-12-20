"""FastAPI entry point.  Run with:  uvicorn app.main:app --reload   then open /docs (Swagger UI)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routers import advisor, assistant, auth, calculator, finance
from app.services.errors import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables on startup
    yield


app = FastAPI(
    title="SmartNivesh API",
    description="Personal finance platform with JWT auth, calculators, a rule-based advisor "
                "and an AI assistant (RAG + Text-to-SQL).",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    """Global exception handling: every AppError becomes a clean JSON error."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


for r in (auth.router, finance.router, calculator.router, advisor.router, assistant.router):
    app.include_router(r)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "app": "SmartNivesh API", "docs": "/docs"}
