from typing import Tuple, Optional
from semantic_kernel import Kernel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.search_agent import SearchAgent
from app.agents.llm_agent import LLMAgent

class HandoffOrchestration:
    """Orchestrates the handoff between search and LLM agents."""

    def __init__(self, kernel: Kernel, session: AsyncSession):
        self.search_agent = SearchAgent(kernel, session)
        self.llm_agent = LLMAgent(kernel)

    async def process_question(self, question: str) -> Tuple[str, str]:
        """
        Process a question through the agent pipeline.
        First tries SearchAgent, then falls back to LLMAgent if needed.
        Returns: (agent_name, answer)
        """
        # Try search agent first
        agent_name, answer = await self.search_agent.handle_question(question)
        
        # If search agent couldn't handle it, use LLM agent
        if not agent_name or not answer:
            agent_name, answer = await self.llm_agent.handle_question(question)
            
        return agent_name, answer