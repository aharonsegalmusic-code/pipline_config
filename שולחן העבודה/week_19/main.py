"""
FastAPI + Elasticsearch Event Search System

Run:  uvicorn main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""

from fastapi import FastAPI
from routers import index_mgmt, crud, search, analytics, utilities

app = FastAPI(
    title="Event Search System",
    description="Border event indexing & search with Elasticsearch",
    version="1.0.0",
)

# Register all routers
app.include_router(index_mgmt.router)
app.include_router(crud.router)
app.include_router(search.router)
app.include_router(analytics.router)
app.include_router(utilities.router)
