from typing import Optional
from semantic_kernel import Kernel
from domain.repositories import FilmRepository
from sqlalchemy.ext.asyncio import AsyncSession

class SearchAgent:
    """Agent for searching film information in the database."""

    def __init__(self, kernel: Kernel, session: AsyncSession):
        self.kernel = kernel
        self.film_repo = FilmRepository(session)

    async def handle_question(self, question: str) -> tuple[str, Optional[str]]:
        """
        Handle a user question by searching for film information.
        Returns: (agent_name, answer)
        """
        # Check if question is about films
        if "film" not in question.lower():
            return None, None

        # Search for films based on the question
        # This is a simple implementation - could be enhanced with better search
        films = await self.film_repo.get_films(limit=1)
        if not films:
            return None, None

        film = films[0]
        answer = f"Found film: {film.title}. "
        if film.description:
            answer += f"Description: {film.description}"

        return "SearchAgent", answer