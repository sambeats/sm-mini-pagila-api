import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_list_films(client: AsyncClient):
    """Test listing films endpoint."""
    response = await client.get("/films")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

@pytest.mark.asyncio
async def test_list_films_with_category(client: AsyncClient):
    """Test listing films with category filter."""
    response = await client.get("/films?category=Action")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)