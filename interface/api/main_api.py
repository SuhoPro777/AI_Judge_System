"""
AI Judge System — Main API
FastAPI asosiy endpointlar
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional
import time
import logging

from core.orchestrator import get_orchestrator, Orchestrator

logger = logging.getLogger(__name__)

app = FastAPI(
    title       = "AI Judge System API",
    description = "Sun'iy intellekt asosidagi huquqiy tahlil tizimi",
    version     = "1.0.0",
    docs_url    = "/docs",
    redoc_url   = "/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


# ─── Pydantic modellari ───────────────────────────────────────────────────────

class CreateCaseRequest(BaseModel):
    title:       str
    description: str
    case_type:   str              = "general"
    parties:     List[Dict]       = []
    laws:        List[str]        = []

class AddEvidenceRequest(BaseModel):
    type:             str
    content:          str
    source:           str         = "unknown"
    reliability:      float       = 0.7
    relevance:        float       = 0.7
    supports_verdict: Optional[bool] = None

class ChatRequest(BaseModel):
    message:    str
    session_id: Optional[str] = None
    case_id:    Optional[str] = None

class AnalyzeRequest(BaseModel):
    reasoning_mode: str = "standard"


# ─── Dependency ───────────────────────────────────────────────────────────────

async def get_orc() -> Orchestrator:
    return get_orchestrator()


# ─── Root ────────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"name": "AI Judge System", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health(orc: Orchestrator = Depends(get_orc)):
    return await orc.health_check()


# ─── Case endpoints ───────────────────────────────────────────────────────────

@app.post("/api/v1/cases")
async def create_case(req: CreateCaseRequest, orc: Orchestrator = Depends(get_orc)):
    resp = await orc.create_case(
        title       = req.title,
        description = req.description,
        case_type   = req.case_type,
        parties     = req.parties,
    )
    if not resp.success:
        raise HTTPException(400, resp.error)
    return resp.to_dict()


@app.get("/api/v1/cases/{case_id}")
async def get_case(case_id: str, orc: Orchestrator = Depends(get_orc)):
    case = orc.core._cases.get(case_id)
    if not case:
        raise HTTPException(404, "Ish topilmadi")
    return case.to_dict()


@app.post("/api/v1/cases/{case_id}/evidence")
async def add_evidence(case_id: str, req: AddEvidenceRequest, orc: Orchestrator = Depends(get_orc)):
    resp = await orc.add_evidence(case_id, req.dict())
    if not resp.success:
        raise HTTPException(400, resp.error)
    return resp.to_dict()


@app.post("/api/v1/cases/{case_id}/analyze")
async def analyze_case(case_id: str, req: AnalyzeRequest, orc: Orchestrator = Depends(get_orc)):
    resp = await orc.analyze_case(case_id, reasoning_mode=req.reasoning_mode)
    if not resp.success:
        raise HTTPException(400, resp.error)
    return resp.to_dict()


# ─── Chat endpoint ────────────────────────────────────────────────────────────

@app.post("/api/v1/chat")
async def chat(req: ChatRequest, orc: Orchestrator = Depends(get_orc)):
    resp = await orc.chat(
        message    = req.message,
        session_id = req.session_id,
        case_id    = req.case_id,
    )
    if not resp.success:
        raise HTTPException(400, resp.error)
    return resp.to_dict()


# ─── Startup / Shutdown ───────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    orc = get_orchestrator()
    await orc.start()
    logger.info("API tayyor")


@app.on_event("shutdown")
async def shutdown():
    orc = get_orchestrator()
    await orc.stop()
