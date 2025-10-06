"""PostgreSQL type configuration for SQLModel."""
from sqlalchemy import TypeDecorator, Text, ARRAY, Integer

class TSVector(TypeDecorator):
    """PostgreSQL tsvector type."""
    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return value

    def process_result_value(self, value, dialect):
        return value

class Year(TypeDecorator):
    """PostgreSQL year type."""
    impl = Integer
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return int(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return int(value)