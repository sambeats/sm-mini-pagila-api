from fastapi import FastAPI
from core.logging import configure_logging
from core.db import init_db
from app.api.v1 import film_routes, customer_routes, ai_routes

# Configure logging
configure_logging()

# Create FastAPI app
app = FastAPI(
    title="Mini Pagila API",
    description="FastAPI implementation of Pagila with streaming features",
    version="1.0.0"
)

# Add routers
app.include_router(film_routes.router, prefix="/api/v1/films", tags=["Films"])
app.include_router(customer_routes.router, prefix="/api/v1/customers", tags=["Customers"])
app.include_router(ai_routes.router, prefix="/api/v1", tags=["AI"])

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    await init_db()