from datetime import datetime
from pydantic import BaseModel

class RentalCreate(BaseModel):
    """Request model for creating a rental."""
    inventory_id: int
    staff_id: int

class RentalResponse(BaseModel):
    """Response model for rentals."""
    rental_id: int
    rental_date: datetime
    inventory_id: int
    customer_id: int
    staff_id: int
    return_date: datetime | None
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True