import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_ai_ask_endpoint(client: AsyncClient):
    """Test AI ask endpoint."""
    response = await client.get("/ai/ask?question=Tell me about Star Wars")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream"

@pytest.mark.asyncio
async def test_ai_summary_endpoint(client: AsyncClient):
    """Test AI summary endpoint."""
    response = await client.post(
        "/ai/summary",
        json={"film_id": 1}
    )
    assert response.status_code == 200
    data = response.json()
    assert "title" in data
    assert "rating" in data
    assert "recommended" in data
    assert isinstance(data["recommended"], bool)