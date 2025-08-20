from fastapi import FastAPI
from app.config import settings
from app.db_init import main as db_init_main
from app.routers import runs
from utils.logging import setup_logging

app = FastAPI(title=settings.app_name)

setup_logging()

@app.on_event("startup")
def startup():
    # Ensure DB tables exist
    db_init_main()

@app.get("/health")
def health():
    return {"status": "ok", "env": settings.environment}

app.include_router(runs.router)
