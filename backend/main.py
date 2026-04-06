"""Lazos API - FastAPI backend for the pet platform."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine
from routers import (
    auth_router, pets_router, scans_router,
    friendships_router, medical_records_router, appointments_router,
)

app = FastAPI(
    title="Lazos API",
    description="API para la plataforma de mascotas Lazos - Conectando collares, uniendo ladridos",
    version="1.0.0",
)


@app.on_event("startup")
def migrate_photo_url():
    """Ensure photo_url column is TEXT type for base64 storage."""
    try:
        with engine.connect() as conn:
            conn.execute(__import__("sqlalchemy").text(
                'ALTER TABLE pets ALTER COLUMN photo_url TYPE TEXT'
            ))
            conn.commit()
    except Exception:
        pass  # Column may already be TEXT

cors_regex = os.getenv(
    "CORS_ORIGIN_REGEX",
    r"http://localhost:\d+",
)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=cors_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(pets_router)
app.include_router(scans_router)
app.include_router(friendships_router)
app.include_router(medical_records_router)
app.include_router(appointments_router)


@app.get("/")
def root():
    return {
        "name": "Lazos API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
