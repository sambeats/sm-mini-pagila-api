from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from domain.repositories import FilmRepository
from domain.models import Film

class FilmService:
    """Service layer for film operations."""
    
    def __init__(self, session: Optional[AsyncSession] = None):
        self.session = session
        self._repository = FilmRepository(session) if session else None

    async def get_film(self, film_id: int) -> Optional[Film]:
        """Get a film by its ID."""
        if not self._repository:
            return None
        return await self._repository.get_film_by_id(film_id)

    async def search_films(self, query: str) -> List[Film]:
        """Search for films matching the query."""
        if not self._repository:
            return []
        return await self._repository.search_films(query)

    async def get_all_films(self, skip: int = 0, limit: int = 10) -> List[Film]:
        """Get all films with pagination."""
        if not self._repository:
            return []
        return await self._repository.get_all_films(skip=skip, limit=limit)

    async def get_films_by_category(self, category: str, skip: int = 0, limit: int = 10) -> List[Film]:
        """Get films by category with pagination."""
        if not self._repository:
            return []
        return await self._repository.get_films_by_category(category, skip=skip, limit=limit)