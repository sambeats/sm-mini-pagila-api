# Mini-Pagila API with Streaming Features

A modern API for the Pagila (sample DVD rental) database, extended with streaming capabilities. Built with FastAPI and PostgreSQL.

## Quick Start

### Prerequisites

1. **Install PostgreSQL** (if not already installed)
```powershell
winget install PostgreSQL.PostgreSQL
```

2. **Install Python 3.12**
```powershell
winget install Python.Python.3.12
```

3. **Configure PostgreSQL**
```powershell
# Set PostgreSQL password for setup (replace with your actual password)
$env:PGPASSWORD = 'your_postgres_password'
```

This project extends the standard Pagila database (a sample DVD rental database) with new streaming-related features.

## What's New?
- **Streaming Availability**: Track which films are available for streaming
- **Streaming Subscriptions**: Manage customer streaming subscriptions
- **AI-Enhanced Search**: Use AI to help customers find content

## Project Setup

### 1. Environment Setup

1. **Clone the repository**
```powershell
git clone https://github.com/your-username/mini-pagila-api.git
cd mini-pagila-api
```

2. **Create and activate virtual environment**
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

3. **Install poetry and dependencies**
```powershell
# Install Poetry
python -m pip install poetry

# Install all project dependencies
poetry install

# Install system-specific dependencies
poetry add psycopg2-binary python-dotenv
```

### 2. Database Setup

1. **Install PostgreSQL** (if not already installed)
```powershell
winget install PostgreSQL.PostgreSQL
```

2. **Initialize the Database**
```powershell
# Create fresh database
poetry run psql -U postgres -c "DROP DATABASE IF EXISTS pagila;" -c "CREATE DATABASE pagila;"

# Download and import Pagila data
Invoke-WebRequest -Uri https://raw.githubusercontent.com/devrimgunduz/pagila/master/pagila-schema.sql -OutFile pagila-schema.sql
Invoke-WebRequest -Uri https://raw.githubusercontent.com/devrimgunduz/pagila/master/pagila-data.sql -OutFile pagila-data.sql

# Import base schema and data
poetry run psql -U postgres -d pagila -f pagila-schema.sql
poetry run psql -U postgres -d pagila -f pagila-data.sql

# Add streaming features
poetry run alembic upgrade head
```

3. **Verify Setup**
```powershell
# Check database tables
poetry run psql -U postgres -d pagila -c "\dt"

# Verify streaming features
poetry run psql -U postgres -d pagila -c "\d film"                 # Should show streaming_available column
poetry run psql -U postgres -d pagila -c "\d streaming_subscription"  # Should show new table
```

### 3. Configuration

1. **Create environment file**
Create a `.env` file with database credentials:
```ini
# Database Configuration
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/pagila
OPENAI_API_KEY=your_api_key_here

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
```

2. **Verify database setup**
```powershell
# Check if tables are created correctly
poetry run psql -U postgres -d pagila -c "\dt"

# Check if streaming features are available
poetry run psql -U postgres -d pagila -c "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'film' AND column_name = 'streaming_available';"
```

## Database Structure

### Original Pagila Tables
The base schema includes standard DVD rental tables:
- `film`: Movie information
- `customer`: Customer details
- `rental`: DVD rental records
- `payment`: Payment transactions
- ... (and other DVD rental related tables)

### New Streaming Features
We've added:
1. **Film Streaming Status**
   - New column `streaming_available` in `film` table
   - Tracks which movies can be streamed online

2. **Streaming Subscriptions**
   - New table `streaming_subscription`
   - Fields:
     - `id`: Primary key
     - `customer_id`: Links to customer
     - `plan_name`: Subscription tier
     - `start_date`: When subscription started
     - `end_date`: When subscription ends (if any)

## API Usage

### Running the API
```powershell
poetry run uvicorn app.main:app --reload
```

### Available Endpoints and Example URIs

1. **Films Endpoint (GET /api/v1/films)**

List films with pagination and optional category filter.

```bash
# Basic listing (first page, default 10 items)
GET http://localhost:8000/api/v1/films

# With pagination
GET http://localhost:8000/api/v1/films?page=2&page_size=15

# With category filter
GET http://localhost:8000/api/v1/films?category=Action

# With both pagination and category
GET http://localhost:8000/api/v1/films?page=1&page_size=15&category=Comedy
```

2. **Create Rental (POST /api/v1/customers/{id}/rentals)**

Create a new rental for a customer. Requires DVD admin authentication.

```bash
POST http://localhost:8000/api/v1/customers/1/rentals
Headers:
  Authorization: Bearer dvd_admin
Body:
{
    "inventory_id": 1,
    "staff_id": 1
}
```

### Testing with curl

1. **List Films (various examples)**
```bash
# Basic listing (first page)
curl "http://localhost:8000/api/v1/films"

# With pagination
curl "http://localhost:8000/api/v1/films?page=2&page_size=15"

# With category filter
curl "http://localhost:8000/api/v1/films?category=Action"

# With both pagination and category
curl "http://localhost:8000/api/v1/films?page=1&page_size=15&category=Comedy"
```

2. **Create Rental**
```bash
# Create a new rental
curl -X POST "http://localhost:8000/api/v1/customers/1/rentals" \
     -H "Authorization: Bearer dvd_admin" \
     -H "Content-Type: application/json" \
     -d '{"inventory_id": 1, "staff_id": 1}'
```

### Response Examples

1. **Films Response**
```json
[
  {
    "film_id": 1,
    "title": "ACADEMY DINOSAUR",
    "description": "A Epic Drama of a Feminist And a Mad Scientist who must Battle a Teacher in The Canadian Rockies",
    "release_year": 2006,
    "language_id": 1,
    "rental_duration": 6,
    "rental_rate": 0.99,
    "length": 86,
    "replacement_cost": 20.99,
    "rating": "PG",
    "special_features": ["Deleted Scenes", "Behind the Scenes"],
    "streaming_available": false
  }
  // ... more films
]
```

2. **Rental Creation Response**
```json
{
  "rental_id": 16050,
  "rental_date": "2025-10-04T15:30:00Z",
  "inventory_id": 1,
  "customer_id": 1,
  "staff_id": 1,
  "return_date": null
}
```

### Error Responses

1. **Unauthorized (401)**
```json
{
  "detail": "Not authenticated"
}
```

2. **Invalid Token (401)**
```json
{
  "detail": "Invalid authentication token"
}
```

3. **Invalid Page Parameters (422)**
```json
{
  "detail": [
    {
      "loc": ["query", "page"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

## Development Notes

### Database Migrations
- Original Pagila schema is untouched
- Streaming features are added via Alembic migrations
- All changes are reversible using `alembic downgrade`

### Testing
```powershell
# Run all tests
poetry run pytest

# Run specific test file
poetry run pytest tests/test_streaming.py
```

### Code Style
```powershell
# Format code
poetry run black .

# Check types
poetry run mypy .
```

Create a `.env` file:

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/pagila
OPENAI_API_KEY=your_api_key_here
DVD_ADMIN_TOKEN=dvd_admin
```

## Running the Application

```bash
uvicorn app.main:app --reload
```

## API Endpoints

### CRUD Endpoints

1. Get Films (paginated with optional category filter)
```bash
curl "http://localhost:8000/films?page=1&page_size=10&category=Action"
```

2. Create Rental (requires authentication)
```bash
curl -X POST "http://localhost:8000/customers/1/rentals" \
     -H "Authorization: Bearer dvd_admin" \
     -H "Content-Type: application/json" \
     -d '{"inventory_id": 1, "staff_id": 1}'
```

### AI Endpoints

The API provides two AI-powered endpoints that leverage Azure OpenAI or OpenAI services (configurable via settings) for intelligent analysis and natural language interaction with the film database.

#### 1. Ask Questions (GET /api/v1/ai/ask)

Stream natural language responses about films in the database.

**Request:**
- Method: GET
- Endpoint: `/api/v1/ai/ask`
- Query Parameters:
  - `question` (required): The question to ask about films

**Example Requests:**
```bash
# Basic film query
curl "http://localhost:8000/api/v1/ai/ask?question=What%20are%20some%20comedy%20films%20available%3F"

# Specific film information
curl "http://localhost:8000/api/v1/ai/ask?question=Tell%20me%20about%20the%20film%20ACADEMY%20DINOSAUR"

# Rental information query
curl "http://localhost:8000/api/v1/ai/ask?question=What%20is%20the%20rental%20duration%20for%20recent%20films%3F"
```

**Response:**
- Content-Type: `text/event-stream`
- Format: Server-Sent Events (SSE)
- Each chunk is prefixed with `data: `
- Stream ends with `data: [DONE]`

```text
data: Here are some comedy films in our database:

data: 1. ACE GOLDFINGER - A comedy about a talented car washer...

data: 2. ADAPTATION HOLES - A touching comedy about...

data: [DONE]
```

#### 2. Film Summaries (POST /api/v1/ai/summary)

Generate AI-powered structured summaries of films.

**Request:**
- Method: POST
- Endpoint: `/api/v1/ai/summary`
- Content-Type: `application/json`
- Body:
  ```json
  {
    "film_id": number  // The ID of the film to summarize
  }
  ```

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/ai/summary" \
     -H "Content-Type: application/json" \
     -d '{"film_id": 1}'
```

**Response:**
- Content-Type: `application/json`
- Structure:
  ```json
  {
    "title": "Film title",
    "summary": "2-3 sentence plot summary",
    "genre": "Primary genre",
    "key_themes": ["Theme 1", "Theme 2"],
    "notable_elements": {
      "setting": "Location/period",
      "runtime": "Duration in minutes",
      "rating": "Film rating"
    },
    "rental_info": {
      "rate": "Rental cost",
      "duration": "Rental period"
    }
  }
  ```

**Example Response:**
```json
{
  "title": "ACADEMY DINOSAUR",
  "summary": "A compelling drama that explores feminist themes through an unlikely confrontation between a feminist and a mad scientist. Set against the backdrop of the Canadian Rockies, the story unfolds as they must overcome their differences to battle a teacher.",
  "genre": "Drama",
  "key_themes": [
    "Feminism",
    "Science",
    "Education",
    "Conflict Resolution"
  ],
  "notable_elements": {
    "setting": "Canadian Rockies",
    "runtime": "86 minutes",
    "rating": "PG",
    "special_features": ["Deleted Scenes", "Behind the Scenes"]
  },
  "rental_info": {
    "rate": "$0.99",
    "duration": "6 days",
    "replacement_cost": "$20.99"
  }
}
```

**Error Responses:**

1. Film Not Found (404):
```json
{
  "detail": "Film not found"
}
```

2. Invalid Request (400):
```json
{
  "detail": "film_id is required"
}
```

3. AI Service Error (500):
```json
{
  "detail": "Failed to generate summary: Service temporarily unavailable"
}
```

#### Configuration

The AI features can be configured through environment variables:

```env
# Choose between Azure OpenAI and OpenAI
USE_AZURE_OPENAI=true

# Azure OpenAI Settings
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_DEPLOYMENT_NAME=deployment_name

# Or regular OpenAI Settings
OPENAI_API_KEY=your_api_key
```

### Handoff Agent Endpoints (Phase 2)

1. Film Search Query
```bash
curl -X POST "http://localhost:8000/ai/handoff" \
     -H "Content-Type: application/json" \
     -d '{"question":"What is the rental rate for the film Alien?"}'
```

2. General Knowledge Query
```bash
curl -X POST "http://localhost:8000/ai/handoff" \
     -H "Content-Type: application/json" \
     -d '{"question":"Who won the FIFA World Cup in 2022?"}'
```


## Testing

### How to Run All Tests Easily

All tests are written to run without any async test plugin required. Most endpoint and backend logic tests use sync-style wrappers and mocks for reliable, fast verification.

**To run all tests:**

```powershell
poetry run pytest -v
```

**To run a specific test file:**

```powershell
poetry run pytest tests/test_ai_routes.py -v
poetry run pytest tests/test_ai_kernel.py -v
```

**What to expect:**
- All tests should pass (no skipped tests)
- No async plugin or special setup required
- Mocks are used for API and backend logic to ensure fast, isolated testing

**Troubleshooting:**
- If you see skipped tests, ensure you are using the provided sync-style test files
- If you want to use async tests, install `pytest-asyncio` and add the `@pytest.mark.asyncio` decorator

**Example output:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.0, pytest-7.4.4, pluggy-1.6.0
collected 10 items

tests/test_ai_routes.py::test_ask_endpoint_streaming PASSED
tests/test_ai_routes.py::test_ask_endpoint_missing_question PASSED
tests/test_ai_routes.py::test_summary_endpoint_success PASSED
tests/test_ai_routes.py::test_summary_endpoint_film_not_found PASSED
tests/test_ai_routes.py::test_summary_endpoint_invalid_request PASSED
tests/test_ai_routes.py::test_summary_endpoint_ai_error PASSED
tests/test_ai_kernel.py::test_stream_chat_returns_string PASSED
tests/test_ai_kernel.py::test_stream_chat_yields_chunk_content PASSED
tests/test_ai_kernel.py::test_summarize_film_not_found PASSED
tests/test_ai_kernel.py::test_summarize_film_success PASSED
======================== 10 passed, 0 skipped in 0.10s ========================
```

## Project Structure

```
pagila_api/
├── app/                    # FastAPI entry-point
│   ├── api/
│   │   └── v1/
│   │       ├── film_routes.py
│   │       ├── rental_routes.py
│   │       └── ai_routes.py
│   └── agents/            # Phase 2 agents
│       ├── llm_agent.py
│       └── search_agent.py
├── domain/                # Business logic
│   ├── models.py
│   ├── repositories.py
│   └── services.py
├── core/                  # Infrastructure
│   ├── config.py
│   ├── auth.py
│   ├── logging.py
│   ├── db.py
│   └── ai_kernel.py
├── migrations/           # Alembic migrations
├── tests/               # pytest test suite
└── pyproject.toml      # Poetry dependencies
```

## Design Decisions

1. **Vertical Slice Architecture**: Each feature has its routes, services, and repositories grouped together.
2. **Clean Architecture**: Business logic is separated from infrastructure concerns.
3. **Dependency Injection**: Services and repositories are injected via FastAPI's dependency system.
4. **Async First**: All database operations and external calls are async.
5. **Type Safety**: Full mypy type checking and Pydantic models throughout.