from fastapi import APIRouter, Depends, Security
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from core.db import get_session
from core.auth import get_token_header
from domain.models import Rental
from domain.repositories import RentalRepository, CustomerRepository
from domain.services import RentalService

router = APIRouter()

class RentalCreate(BaseModel):
    """Request model for creating a rental."""
    inventory_id: int
    staff_id: int

async def get_rental_service(session: AsyncSession = Depends(get_session)) -> RentalService:
    """Dependency for rental service."""
    rental_repository = RentalRepository(session)
    customer_repository = CustomerRepository(session)
    return RentalService(rental_repository, customer_repository)

@router.post("/customers/{customer_id}/rentals", response_model=Rental)
async def create_rental(
    customer_id: int,
    rental: RentalCreate,
    service: RentalService = Depends(get_rental_service),
    token: str = Security(get_token_header)
):
    """Create a new rental for a customer."""
    return await service.create_rental(
        customer_id=customer_id,
        inventory_id=rental.inventory_id,
        staff_id=rental.staff_id
    )