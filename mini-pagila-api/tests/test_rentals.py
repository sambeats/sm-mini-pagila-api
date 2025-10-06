import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_rental(client: AsyncClient):
    """Test creating a rental endpoint."""
    response = await client.post(
        "/customers/1/rentals",
        headers={"Authorization": "Bearer dvd_admin"},
        json={
            "inventory_id": 1,
            "staff_id": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == 1
    assert data["inventory_id"] == 1

@pytest.mark.asyncio
async def test_create_rental_unauthorized(client: AsyncClient):
    """Test creating a rental without authentication."""
    response = await client.post(
        "/customers/1/rentals",
        json={
            "inventory_id": 1,
            "staff_id": 1
        }
    )
    assert response.status_code == 401