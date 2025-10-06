from datetime import datetime
from enum import Enum
from typing import Optional, List, Literal
from sqlmodel import SQLModel, Field, Relationship
from .db_types import TSVector, Year, ARRAY
from sqlalchemy import Text, String

RatingType = Literal["G", "PG", "PG-13", "R", "NC-17"]

class Rating:
    """Available movie ratings."""
    G = "G"
    PG = "PG"
    PG_13 = "PG-13"
    R = "R"
    NC_17 = "NC-17"
    
    @classmethod
    def values(cls) -> List[str]:
        """Get all valid rating values."""
        return [cls.G, cls.PG, cls.PG_13, cls.R, cls.NC_17]

# Create the FilmCategory class first to avoid circular imports
class FilmCategory(SQLModel, table=True):
    """Film-Category association model."""
    __tablename__ = "film_category"

    film_id: int = Field(foreign_key="film.film_id", primary_key=True)
    category_id: int = Field(foreign_key="category.category_id", primary_key=True)
    last_update: datetime = Field(default_factory=datetime.utcnow)
    
    film: "Film" = Relationship(back_populates="film_categories")
    category: "Category" = Relationship(back_populates="film_categories")

class Category(SQLModel, table=True):
    """Category model."""
    __tablename__ = "category"

    category_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=25)
    last_update: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    film_categories: List[FilmCategory] = Relationship(back_populates="category")
    films: List["Film"] = Relationship(back_populates="categories", link_model=FilmCategory)

class Film(SQLModel, table=True):
    """Film model."""
    
    __tablename__ = "film"
    
    film_id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: Optional[str] = None
    release_year: Optional[int] = Field(sa_type=Year)
    language_id: int = Field(foreign_key="language.language_id")
    original_language_id: Optional[int] = Field(foreign_key="language.language_id", default=None)
    rental_duration: int = Field(default=3)
    rental_rate: float = Field(default=4.99)
    length: Optional[int] = None
    replacement_cost: float = Field(default=19.99)
    rating: Optional[str] = Field(default=Rating.G, sa_column=String(5))
    last_update: datetime = Field(default_factory=datetime.utcnow)
    special_features: Optional[List[str]] = Field(sa_type=ARRAY(Text))
    fulltext: Optional[str] = Field(sa_type=TSVector)
    streaming_available: bool = Field(default=False)
    
    # Relationships
    film_categories: List[FilmCategory] = Relationship(back_populates="film")
    categories: List[Category] = Relationship(back_populates="films", link_model=FilmCategory)
    inventories: List["Inventory"] = Relationship(back_populates="film")
    language: "Language" = Relationship(
        back_populates="films",
        sa_relationship_kwargs={
            "primaryjoin": "Film.language_id == Language.language_id"
        }
    )
    original_language: Optional["Language"] = Relationship(
        back_populates="films_original",
        sa_relationship_kwargs={
            "primaryjoin": "Film.original_language_id == Language.language_id"
        }
    )

class Staff(SQLModel, table=True):
    """Staff model."""
    
    __tablename__ = "staff"
    
    staff_id: Optional[int] = Field(default=None, primary_key=True)
    first_name: str
    last_name: str
    email: str
    active: bool = True
    username: str
    password: Optional[str] = None
    last_update: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    rentals: List["Rental"] = Relationship(back_populates="staff")

class Customer(SQLModel, table=True):
    """Customer model."""
    
    __tablename__ = "customer"
    
    customer_id: Optional[int] = Field(default=None, primary_key=True)
    first_name: str
    last_name: str
    email: str
    active: bool = True
    
    # Relationships
    rentals: list["Rental"] = Relationship(back_populates="customer")
    streaming_subscriptions: List["StreamingSubscription"] = Relationship(back_populates="customer")

class Language(SQLModel, table=True):
    """Language model."""
    __tablename__ = "language"

    language_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=20)
    last_update: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    films: List[Film] = Relationship(
        back_populates="language",
        sa_relationship_kwargs={
            "primaryjoin": "Film.language_id == Language.language_id"
        }
    )
    films_original: List[Film] = Relationship(
        back_populates="original_language",
        sa_relationship_kwargs={
            "primaryjoin": "Film.original_language_id == Language.language_id"
        }
    )

class Rental(SQLModel, table=True):
    """Rental model."""
    
    __tablename__ = "rental"
    
    rental_id: Optional[int] = Field(default=None, primary_key=True)
    rental_date: datetime = Field(default_factory=datetime.utcnow)
    inventory_id: int = Field(foreign_key="inventory.inventory_id")
    customer_id: int = Field(foreign_key="customer.customer_id")
    staff_id: int = Field(foreign_key="staff.staff_id")
    return_date: Optional[datetime] = None
    
    # Relationships
    customer: Optional[Customer] = Relationship(back_populates="rentals")
    inventory: "Inventory" = Relationship(back_populates="rentals")
    staff: Staff = Relationship(back_populates="rentals")

class Inventory(SQLModel, table=True):
    """Inventory model."""
    
    __tablename__ = "inventory"
    
    inventory_id: Optional[int] = Field(default=None, primary_key=True)
    film_id: int = Field(foreign_key="film.film_id")
    store_id: int
    last_update: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    film: Film = Relationship(back_populates="inventories")
    rentals: List[Rental] = Relationship(back_populates="inventory")

class StreamingSubscription(SQLModel, table=True):
    """Streaming subscription model."""
    
    __tablename__ = "streaming_subscription"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customer.customer_id")
    plan_name: str
    start_date: datetime = Field(default_factory=datetime.utcnow)
    end_date: Optional[datetime] = None
    
    # Relationships
    customer: "Customer" = Relationship(back_populates="streaming_subscriptions")