from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from domain.models import Rental, Customer, Inventory, Staff
from domain.repositories import RentalRepository, CustomerRepository, StaffRepository
from domain.database import get_session
from app.schemas.rental import RentalCreate, RentalResponse
from app.auth.token import dvd_admin_auth

router = APIRouter()

@router.post("/{customer_id}/rentals", response_model=RentalResponse)
async def create_rental(
    customer_id: int,
    rental_data: RentalCreate,
    token: HTTPAuthorizationCredentials = Depends(dvd_admin_auth),
    session: AsyncSession = Depends(get_session)
) -> Rental:
    """Create a new rental for a customer."""
    # Initialize repositories
    rental_repo = RentalRepository(session)
    customer_repo = CustomerRepository(session)
    staff_repo = StaffRepository(session)
    
    # Check if customer exists
    customer = await customer_repo.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
        
    # Check if staff exists
    staff = await staff_repo.get_staff(rental_data.staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    # Create new rental
    new_rental = Rental(
        inventory_id=rental_data.inventory_id,
        customer_id=customer_id,
        staff_id=rental_data.staff_id
    )
    
    return await rental_repo.create_rental(new_rental)

@router.get("/{customer_id}/rentals", response_model=List[Rental])
async def get_customer_rentals(
    customer_id: int,
    session: AsyncSession = Depends(get_session)
) -> List[Rental]:
    """Get all rentals for a customer."""
    # Initialize repositories
    rental_repo = RentalRepository(session)
    customer_repo = CustomerRepository(session)
    
    # Check if customer exists
    customer = await customer_repo.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return await rental_repo.get_customer_rentals(customer_id)