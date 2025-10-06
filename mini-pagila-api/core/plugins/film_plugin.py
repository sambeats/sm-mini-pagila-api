from typing import Optional, Dict, Any
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from sqlalchemy.ext.asyncio import AsyncSession
from app.service.film_service import FilmService
from domain.database import get_session

class FilmPlugin:
    """A plugin for interacting with film data in the database."""
    
    def __init__(self):
        self._session: Optional[AsyncSession] = None
        self._service: Optional[FilmService] = None

    async def _get_service(self) -> FilmService:
        """Get or create the film service with a session."""
        if not self._session:
            self._session = await anext(get_session())
        if not self._service:
            self._service = FilmService(self._session)
        return self._service

    @kernel_function(description="Get details about a specific film by ID", name="get_film_details")
    async def get_film_details(self, film_id: int) -> str:
        """Get formatted details about a specific film."""
        service = await self._get_service()
        film = await service.get_film(film_id)
        if not film:
            return "Film not found"
        
        return f"""Title: {film.title}
            Release Year: {film.release_year}
            Rating: {film.rating}
            Description: {film.description}
            Length: {film.length} minutes
            Rental Rate: ${film.rental_rate}
            Replacement Cost: ${film.replacement_cost}
            """

    @kernel_function(description="Get a list of films matching a query", name="search_films")
    async def search_films(self, query: str) -> str:
        """Search for films matching the given query."""
        service = await self._get_service()
        films = await service.search_films(query)
        if not films:
            return "No films found matching your query"
        
        result = "Found the following films:\n\n"
        for film in films:
            result += f"- {film.title} ({film.release_year}): {film.description[:100]}...\n"
        return result