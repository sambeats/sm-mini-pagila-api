from typing import AsyncGenerator, Any
from fastapi import Request
from fastapi.responses import StreamingResponse

async def collect_stream_response(response: StreamingResponse) -> str:
    """Collect all chunks from a streaming response into a single string."""
    chunks = []
    async for chunk in response.body_iterator:
        if isinstance(chunk, bytes):
            chunk = chunk.decode()
        chunks.append(chunk)
    return "".join(chunks)

def create_mock_stream(responses: list[str]) -> AsyncGenerator[str, None]:
    """Create a mock streaming response generator."""
    async def mock_stream():
        for response in responses:
            yield response
    return mock_stream()