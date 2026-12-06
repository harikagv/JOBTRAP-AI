"""FastAPI entrypoint for JOBTRAP AI."""

from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import get_db
from app.ml.predictor import get_risk_engine
from app.routes import analysis, auth, dashboard
from app.utils.security import hash_password


def _seed_demo_user() -> None:
    """Ensure a documented demo student account exists for academic evaluation."""
    db = get_db()
    users = db.get_collection("Users")
    demo_email = "demo@jobtrapai.edu"
    if not users.find_one({"email": demo_email}):
        users.insert_one(
            {
                "user_id": "USR-DEMO0001",
                "full_name": "Demo Placement Evaluator",
                "email": demo_email,
                "password_hash": hash_password("Demo@1234"),
                "role": "placement_officer",
                "institution": "Demo University Placement Cell",
                "created_at": "2026-01-01T00:00:00+00:00",
            }
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = get_db()
    _seed_demo_user()
    get_risk_engine()
    yield
    db.close()


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Explainable AI-Powered System for Detecting Fraudulent Job and Internship Opportunities",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(analysis.router)
app.include_router(dashboard.router)


@app.get("/api/health")
def health_check():
    db = get_db()
    engine = get_risk_engine()
    return {
        "status": "ok",
        "app": settings.app_name,
        "tagline": settings.app_tagline,
        "database_mode": db.mode,
        "ml_models_loaded": engine.models_loaded,
    }
