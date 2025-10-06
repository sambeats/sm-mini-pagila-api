from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from domain.database import get_session
from domain.models import Film, SQLModel
from domain.repositories import FilmRepository
from domain.services import FilmService

router = APIRouter()

async def get_film_service(session: AsyncSession = Depends(get_session)) -> FilmService:
    """Dependency for film service."""
    repository = FilmRepository(session)
    return FilmService(repository)

@router.get("/", response_model=List[Film])
async def list_films(
    page: int = Query(1, gt=0),
    page_size: int = Query(10, gt=0, le=100),
    category: Optional[str] = None,
    service: FilmService = Depends(get_film_service)
):
    """Get paginated list of films with optional category filter."""
    return await service.get_films(page, page_size, category)