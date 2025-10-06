from semantic_kernel import Kernel
from core.ai_kernel import ai_kernel

class LLMAgent:
    """Agent for handling general questions using LLM."""

    def __init__(self, kernel: Kernel):
        self.kernel = kernel

    async def handle_question(self, question: str) -> tuple[str, str]:
        """
        Handle a user question using the LLM.
        Returns: (agent_name, answer)
        """
        response = await ai_kernel.stream_chat(question)
        answer = ""
        async for chunk in response:
            answer += chunk

        return "LLMAgent", answer