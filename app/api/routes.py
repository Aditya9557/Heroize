from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.services.heroize_service import HeroizeService

router = APIRouter()


class RetrieveRequest(BaseModel):
    query: str
    tradition: Optional[str] = None
    themes: Optional[List[str]] = []
    mode: str = "personalized"


class GenerateRequest(BaseModel):
    query: str
    tradition: Optional[str] = None
    themes: Optional[List[str]] = []
    mode: str = "personalized"
    tone: Optional[str] = "calm"


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/traditions")
async def traditions():
    svc = HeroizeService()
    return svc.get_available_traditions()


@router.get("/themes")
async def themes():
    svc = HeroizeService()
    return svc.get_available_themes()


@router.get("/dataset/info")
async def dataset_info():
    svc = HeroizeService()
    return svc.dataset_statistics()


@router.post("/retrieve")
async def retrieve(req: RetrieveRequest):
    svc = HeroizeService()
    try:
        return svc.retrieve(req.query, req.tradition, req.themes or [], req.mode)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/generate")
async def generate(req: GenerateRequest):
    svc = HeroizeService()
    try:
        return svc.generate_guidance(
            query=req.query,
            tradition=req.tradition,
            themes=req.themes or [],
            tone=req.tone,
            mode=req.mode,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/evaluate")
async def evaluate():
    from evaluation.evaluate import run_evaluation
    return run_evaluation()
