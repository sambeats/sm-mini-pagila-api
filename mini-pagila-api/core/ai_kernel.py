from typing import Optional, AsyncGenerator
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, OpenAIChatCompletion
from semantic_kernel.connectors.ai.chat_completion_client_base import ChatCompletionClientBase
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.functions.kernel_arguments import KernelArguments
from semantic_kernel.connectors.ai.open_ai import AzureChatPromptExecutionSettings, OpenAIChatPromptExecutionSettings

from core.plugins.film_plugin import FilmPlugin
from core.config import settings

class AIKernel:
    """Singleton class for managing Semantic Kernel instance."""
    _instance: Optional['AIKernel'] = None
    _kernel: Optional[Kernel] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_kernel()
        return cls._instance

    def _initialize_kernel(self) -> None:
        """Initialize the Semantic Kernel with appropriate chat completion service."""
        if self._kernel is None:
            self._kernel = Kernel()

            # Set up the chat completion service
            if settings.USE_AZURE_OPENAI:
                chat_service = AzureChatCompletion(
                    deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
                    endpoint=settings.AZURE_OPENAI_ENDPOINT,
                    api_key=settings.AZURE_OPENAI_API_KEY,
                )
                execution_settings = AzureChatPromptExecutionSettings(service_id="azure-chat")
            else:
                chat_service = OpenAIChatCompletion(
                    ai_model_id="gpt-4",
                    api_key=settings.OPENAI_API_KEY,
                )
                execution_settings = OpenAIChatPromptExecutionSettings(service_id="chat-gpt")

            # Add the chat service
            self._kernel.add_service(chat_service)
            
            # Initialize the film plugin
            film_plugin = FilmPlugin()
            
            # Add the film plugin to the kernel
            self._kernel.add_plugin(film_plugin, plugin_name="FilmPlugin")
            
            # Store execution settings
            self._execution_settings = execution_settings

    @property
    def kernel(self) -> Kernel:
        """Get the initialized kernel instance."""
        if self._kernel is None:
            self._initialize_kernel()
        return self._kernel

    async def stream_chat(self, question: str) -> AsyncGenerator[str, None]:
        """Stream responses from the chatbot."""
        chat_service = self.kernel.get_service(type=ChatCompletionClientBase)
        history = ChatHistory()
        history.add_user_message(question)

        async for chunk in chat_service.get_streaming_chat_message_contents(
            chat_history=history,
            settings=self._execution_settings,
            kernel=self.kernel,
            arguments=KernelArguments(),
        ):
            if isinstance(chunk, str):
                yield chunk
            else:
                yield chunk.content

    async def summarize_film(self, film_id: int) -> dict:
        """Get a structured summary of a film."""
        # First get the film details using the plugin
        film_details = await self.kernel.invoke("FilmPlugin", "get_film_details", str(film_id))
        
        if "Film not found" in film_details:
            return {"error": "Film not found"}

        # Create chat history for summarization
        history = ChatHistory()
        history.add_system_message("You are a film expert who provides concise, structured summaries of films.")
        history.add_user_message(f"Please provide a structured summary of this film: {film_details}")

        # Configure settings for JSON response
        settings = self._execution_settings
        settings.response_format = {"type": "json_object"}
        settings.temperature = 0.1

        # Get the summary
        chat_service = self.kernel.get_service(type=ChatCompletionClientBase)
        result = await chat_service.get_chat_message_contents(
            chat_history=history,
            settings=settings,
            kernel=self.kernel,
            arguments=KernelArguments(),
        )
        
        try:
            return result[0].content
        except Exception as e:
            return {"error": f"Failed to generate summary: {str(e)}"}

# Global kernel instance
ai_kernel = AIKernel()
