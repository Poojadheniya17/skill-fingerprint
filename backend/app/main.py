"""
Skill Fingerprint — Evidence-based skill verification engine
Entry point for the FastAPI backend.

Run with:
    uvicorn app.main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import chat, evaluate, profile, readiness, drift, heatmap, case_file

app = FastAPI(
    title="Skill Fingerprint",
    description="Evidence-based, chat-native skill verification engine. "
                 "Evaluates real submitted work + behavioral signals to build "
                 "a queryable skill profile, role readiness gates, drift "
                 "tracking, org-wide heatmaps, and exportable case files.",
    version="0.2.0",
)

# Allow the local frontend (and any origin during demo) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(evaluate.router, prefix="/api/evaluate", tags=["evaluate"])
app.include_router(profile.router, prefix="/api/profile", tags=["profile"])
app.include_router(readiness.router, prefix="/api/readiness", tags=["readiness"])
app.include_router(drift.router, prefix="/api/drift", tags=["drift"])
app.include_router(heatmap.router, prefix="/api/heatmap", tags=["heatmap"])
app.include_router(case_file.router, prefix="/api/case-file", tags=["case-file"])


@app.get("/")
def root():
    return {
        "service": "Skill Fingerprint API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
