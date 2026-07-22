"""Aggregates all v1 routers. New feature routers (evidence, analytics —
Phases 4/6) get included here."""

from fastapi import APIRouter

from app.api.v1.endpoints import articles, auth, health, users, verifications

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(articles.router)
api_router.include_router(verifications.router)
