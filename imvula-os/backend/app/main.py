from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    academy,
    ai,
    assessments,
    digital_twin,
    auth,
    automation,
    compliance,
    guardian,
    health,
    incidents,
    intelligence,
    intelligence_engine,
    notifications,
    quantum,
    threat_intel,
)
from app.core.config import settings
from app.core.database import Base, engine
import app.models  # noqa: F401 — register all models before create_all

if settings.environment != "production":
    Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(quantum.router)
app.include_router(automation.router)
app.include_router(guardian.router)
app.include_router(ai.router)
app.include_router(assessments.router)
app.include_router(intelligence.router)
app.include_router(intelligence_engine.router)
app.include_router(academy.router)
app.include_router(digital_twin.router)
app.include_router(notifications.router)
app.include_router(incidents.router)
app.include_router(compliance.router)
app.include_router(threat_intel.router)
