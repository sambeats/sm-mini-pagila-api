from typing import List, Optional
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from domain.models import Film, Customer, Rental, StreamingSubscription, Category, FilmCategory, Staff, Inventory

class StaffRepository:
    """Repository for Staff-related database operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_staff(self, staff_id: int) -> Optional[Staff]:
        """Get a staff member by ID."""
        query = select(Staff).where(Staff.staff_id == staff_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

class FilmRepository:
    """Repository for Film-related database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_films(self, skip: int = 0, limit: int = 10, category: Optional[str] = None) -> List[Film]:
        """Get paginated list of films with optional category filter."""
        query = (
            select(Film)
            .options(selectinload(Film.categories))
            .options(selectinload(Film.film_categories).selectinload(FilmCategory.category))
        )
        
        if category:
            query = (
                query.join(Film.film_categories)
                .join(FilmCategory.category)
                .where(Category.name == category)
            )
            
        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_film_by_id(self, film_id: int) -> Optional[Film]:
        """Get a film by its ID."""
        query = (
            select(Film)
            .where(Film.film_id == film_id)
            .options(selectinload(Film.categories))
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

class CustomerRepository:
    """Repository for Customer-related database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_customer(self, customer_id: int) -> Optional[Customer]:
        """Get a customer by ID."""
        query = select(Customer).where(Customer.customer_id == customer_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

class RentalRepository:
    """Repository for Rental-related database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_rental(self, rental: Rental) -> Rental:
        """Create a new rental."""
        self.session.add(rental)
        await self.session.commit()
        await self.session.refresh(rental)
        return rental

    async def get_customer_rentals(self, customer_id: int) -> List[Rental]:
        """Get all rentals for a customer."""
        query = select(Rental).where(Rental.customer_id == customer_id)
        result = await self.session.execute(query)
        return result.scalars().all()

class StreamingSubscriptionRepository:
    """Repository for StreamingSubscription-related database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_subscription(self, subscription: StreamingSubscription) -> StreamingSubscription:
        """Create a new streaming subscription."""
        self.session.add(subscription)
        await self.session.commit()
        await self.session.refresh(subscription)
        return subscription

    async def get_customer_subscription(self, customer_id: int) -> Optional[StreamingSubscription]:
        """Get a customer's active subscription."""
        query = (
            select(StreamingSubscription)
            .where(
                StreamingSubscription.customer_id == customer_id,
                StreamingSubscription.end_date.is_(None)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()