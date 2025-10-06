"""Service layer implementations."""
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException, status

from domain.repositories import FilmRepository
from domain.models import Film

class FilmService:
    """Service for film-related operations."""

    def __init__(self, film_repository: FilmRepository):
        self.repository = film_repository

    async def get_films(
        self, page: int = 1, page_size: int = 10, category: Optional[str] = None
    ) -> List[Film]:
        """Get paginated list of films with optional category filter."""
        skip = (page - 1) * page_size
        return await self.repository.get_films(skip, page_size, category)

    async def get_film_by_id(self, film_id: int) -> Film:
        """Get a film by ID."""
        film = await self.repository.get_film_by_id(film_id)
        if not film:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Film with ID {film_id} not found"
            )
        return film