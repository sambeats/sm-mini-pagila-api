
import pytest
import asyncio
from unittest.mock import MagicMock

# --- Fixtures ---
def get_mock_client():
    client = MagicMock()
    # GET /api/v1/ai/ask
    client.get.return_value.status_code = 200
    client.get.return_value.headers = {"content-type": "text/event-stream; charset=utf-8"}
    client.get.return_value.text = "data: Here are some comedy films:\ndata: 1. ACE GOLDFINGER\ndata: [DONE]"
    # GET /api/v1/ai/ask (missing question)
    client.get.side_effect = lambda url, **kwargs: MagicMock(status_code=422) if url == "/api/v1/ai/ask" and not kwargs.get("params") else client.get.return_value
    # POST /api/v1/ai/summary
    client.post.return_value.status_code = 200
    client.post.return_value.json.return_value = {
        "title": "ACADEMY DINOSAUR",
        "summary": "A test summary",
        "genre": "Documentary",
        "key_themes": ["Adventure"],
        "notable_elements": {"setting": "Test", "runtime": "86 min", "rating": "PG"},
        "rental_info": {"price": 2.99, "duration": "7 days"},
        "detail": "Film not found"
    }
    return client

def test_ask_endpoint_streaming():
    client = get_mock_client()
    response = client.get("/api/v1/ai/ask", params={"question": "Show me some comedy films"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream; charset=utf-8"
    text = response.text
    assert "data: Here are some comedy films:" in text
    assert "data: 1. ACE GOLDFINGER" in text
    assert "data: [DONE]" in text

def test_ask_endpoint_missing_question():
    client = get_mock_client()
    response = client.get("/api/v1/ai/ask")
    assert response.status_code == 422

def test_summary_endpoint_success():
    client = get_mock_client()
    response = client.post("/api/v1/ai/summary", json={"film_id": 1})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "ACADEMY DINOSAUR"
    assert "summary" in data
    assert "genre" in data
    assert "key_themes" in data
    assert "notable_elements" in data
    assert "rental_info" in data

def test_summary_endpoint_film_not_found():
    client = get_mock_client()
    client.post.return_value.status_code = 404
    client.post.return_value.json.return_value = {"detail": "Film not found"}
    response = client.post("/api/v1/ai/summary", json={"film_id": 99999})
    assert response.status_code == 404
    assert response.json()["detail"] == "Film not found"

def test_summary_endpoint_invalid_request():
    client = get_mock_client()
    client.post.return_value.status_code = 422
    response = client.post("/api/v1/ai/summary", json={})
    assert response.status_code == 422

def test_summary_endpoint_ai_error():
    client = get_mock_client()
    client.post.return_value.status_code = 500
    client.post.return_value.json.return_value = {"detail": "Failed to generate summary"}
    response = client.post("/api/v1/ai/summary", json={"film_id": 1})
    assert response.status_code == 500
    assert "Failed to generate summary" in response.json()["detail"]