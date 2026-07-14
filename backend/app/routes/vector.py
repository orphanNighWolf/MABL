from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from backend.app.vector_db import index_document_chunks, search_company_knowledge

router = APIRouter(prefix="/vector", tags=["Vector Memory"])

class IndexPayload(BaseModel):
    ticker: str
    document_name: str
    chunks: List[str]

class SearchPayload(BaseModel):
    ticker: str
    query: str
    limit: Optional[int] = 5

@router.post("/index")
async def index_documents(payload: IndexPayload):
    ticker = payload.ticker.upper().strip()
    if not ticker:
        raise HTTPException(status_code=400, detail="Ticker must be provided.")
    if not payload.chunks:
        raise HTTPException(status_code=400, detail="Chunks list must not be empty.")

    try:
        index_document_chunks(
            ticker=ticker,
            document_name=payload.document_name,
            chunks=payload.chunks
        )
        return {"message": f"Successfully indexed {len(payload.chunks)} chunks for ticker {ticker}."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to index documents: {e}")

@router.post("/search")
async def search_documents(payload: SearchPayload):
    ticker = payload.ticker.upper().strip()
    if not ticker:
        raise HTTPException(status_code=400, detail="Ticker must be provided.")
        
    try:
        results = search_company_knowledge(
            ticker=ticker,
            query=payload.query,
            limit=payload.limit
        )
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")
