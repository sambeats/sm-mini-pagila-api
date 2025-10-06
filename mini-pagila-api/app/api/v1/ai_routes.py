from typing import Dict
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from core.ai_kernel import ai_kernel
from domain.database import get_session
from domain.repositories import FilmRepository
from app.agents.orchestration import HandoffOrchestration

router = APIRouter(prefix="/ai")

class FilmSummaryRequest(BaseModel):
    """Request model for film summary."""
    film_id: int

class QuestionRequest(BaseModel):
    """Request model for questions."""
    question: str

@router.get("/ask")
async def ask_question(
    question: str = Query(..., description="Question to ask the AI"),
    session: AsyncSession = Depends(get_session)
) -> StreamingResponse:
    """Stream response to a question about films."""
    async def generate():
        async for chunk in ai_kernel.stream_chat(question):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )

@router.post("/summary")
async def get_film_summary(
    request: FilmSummaryRequest,
    session: AsyncSession = Depends(get_session)
) -> Dict:
    """Get an AI-generated summary of a film."""
    summary = await ai_kernel.summarize_film(request.film_id)
    if "error" in summary:
        raise HTTPException(status_code=404, detail=summary["error"])
    return summary

@router.post("/handoff")
async def handoff_question(
    request: QuestionRequest,
    session: AsyncSession = Depends(get_session)
) -> Dict[str, str]:
    """Process a question through the agent handoff system."""
    orchestration = HandoffOrchestration(ai_kernel.kernel, session)
    agent, answer = await orchestration.process_question(request.question)
    
    return {
        "agent": agent,
        "answer": answer
    }