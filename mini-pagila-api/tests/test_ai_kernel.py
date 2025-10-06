
import pytest
import asyncio
from core.ai_kernel import AIKernel

def test_stream_chat_returns_string():
    kernel = AIKernel()
    class DummyService:
        async def get_streaming_chat_message_contents(self, **kwargs):
            yield "Hello"
            yield "World"
    kernel._kernel = type('K', (), {'get_service': lambda self, type: DummyService()})()
    kernel._execution_settings = None
    result = []
    def run():
        async def inner():
            async for chunk in kernel.stream_chat("Hi"):
                result.append(chunk)
        asyncio.get_event_loop().run_until_complete(inner())
    run()
    assert result == ["Hello", "World"]

def test_stream_chat_yields_chunk_content():
    kernel = AIKernel()
    class DummyChunk:
        def __init__(self, content):
            self.content = content
    class DummyService:
        async def get_streaming_chat_message_contents(self, **kwargs):
            yield DummyChunk("A")
            yield DummyChunk("B")
    kernel._kernel = type('K', (), {'get_service': lambda self, type: DummyService()})()
    kernel._execution_settings = None
    result = []
    def run():
        async def inner():
            async for chunk in kernel.stream_chat("Hi"):
                result.append(chunk)
        asyncio.get_event_loop().run_until_complete(inner())
    run()
    assert result == ["A", "B"]

def test_summarize_film_not_found():
    kernel = AIKernel()
    async def fake_invoke(self, plugin, method, arg):
        return "Film not found"
    kernel._kernel = type('K', (), {'invoke': fake_invoke})()
    kernel._execution_settings = type('S', (), {})()
    def run():
        result = asyncio.get_event_loop().run_until_complete(kernel.summarize_film(123))
        assert result == {"error": "Film not found"}
    run()

def test_summarize_film_success():
    kernel = AIKernel()
    async def fake_invoke(self, plugin, method, arg):
        return "Test Film"
    class DummyService:
        async def get_chat_message_contents(self, **kwargs):
            class DummyResult:
                content = {"title": "Test Film", "summary": "A summary"}
            return [DummyResult()]
    kernel._kernel = type('K', (), {
        'invoke': fake_invoke,
        'get_service': lambda self, type: DummyService()
    })()
    kernel._execution_settings = type('S', (), {})()
    def run():
        result = asyncio.get_event_loop().run_until_complete(kernel.summarize_film(1))
        assert result["title"] == "Test Film"
        assert result["summary"] == "A summary"
    run()
