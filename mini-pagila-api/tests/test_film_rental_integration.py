"""Integration tests for film and rental endpoints."""
import pytest
from httpx import AsyncClient
from fastapi import status

from app.main import app

pytestmark = pytest.mark.asyncio

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
def dvd_admin_headers():
    return {"Authorization": "Bearer dvd_admin"}

async def test_list_films_pagination(client):
    """Test films endpoint with pagination."""
    # Test first page
    response = await client.get("/api/v1/films", params={"page": 1, "page_size": 2})
    assert response.status_code == status.HTTP_200_OK
    films = response.json()
    assert len(films) == 2

    # Test second page
    response = await client.get("/api/v1/films", params={"page": 2, "page_size": 2})
    assert response.status_code == status.HTTP_200_OK
    films_page_2 = response.json()
    assert len(films_page_2) == 2
    # Verify different films on different pages
    assert films[0]["film_id"] != films_page_2[0]["film_id"]

async def test_list_films_with_category(client):
    """Test films endpoint with category filter."""
    category = "Action"
    response = await client.get("/api/v1/films", params={"category": category})
    assert response.status_code == status.HTTP_200_OK
    films = response.json()
    for film in films:
        assert film["category"] == category

async def test_create_rental_success(client, dvd_admin_headers):
    """Test successful rental creation."""
    customer_id = 1
    rental_data = {
        "inventory_id": 1,
        "staff_id": 1
    }
    response = await client.post(
        f"/api/v1/customers/{customer_id}/rentals",
        json=rental_data,
        headers=dvd_admin_headers
    )
    assert response.status_code == status.HTTP_200_OK
    rental = response.json()
    assert rental["customer_id"] == customer_id
    assert rental["inventory_id"] == rental_data["inventory_id"]
    assert rental["staff_id"] == rental_data["staff_id"]
    assert "rental_date" in rental
    assert rental["return_date"] is None

async def test_create_rental_unauthorized(client):
    """Test rental creation without authorization."""
    customer_id = 1
    rental_data = {
        "inventory_id": 1,
        "staff_id": 1
    }
    response = await client.post(
        f"/api/v1/customers/{customer_id}/rentals",
        json=rental_data
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

async def test_create_rental_invalid_token(client):
    """Test rental creation with invalid token."""
    customer_id = 1
    rental_data = {
        "inventory_id": 1,
        "staff_id": 1
    }
    response = await client.post(
        f"/api/v1/customers/{customer_id}/rentals",
        json=rental_data,
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

async def test_create_rental_invalid_customer(client, dvd_admin_headers):
    """Test rental creation with non-existent customer."""
    customer_id = 999999  # Non-existent customer
    rental_data = {
        "inventory_id": 1,
        "staff_id": 1
    }
    response = await client.post(
        f"/api/v1/customers/{customer_id}/rentals",
        json=rental_data,
        headers=dvd_admin_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND

async def test_invalid_page_parameters(client):
    """Test films endpoint with invalid pagination parameters."""
    # Test page = 0
    response = await client.get("/api/v1/films", params={"page": 0})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    # Test negative page size
    response = await client.get("/api/v1/films", params={"page_size": -1})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    # Test too large page size
    response = await client.get("/api/v1/films", params={"page_size": 101})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY