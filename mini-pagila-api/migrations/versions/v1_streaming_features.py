"""Add streaming features

Revision ID: v1
Create Date: 2025-10-04 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'v1'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # Add streaming_available column to film table
    op.add_column('film', sa.Column('streaming_available', sa.Boolean(), server_default='FALSE', nullable=False))
    
    # Create streaming_subscription table
    op.create_table(
        'streaming_subscription',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('plan_name', sa.String(), nullable=False),
        sa.Column('start_date', sa.DateTime(), nullable=False),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['customer_id'], ['customer.customer_id']),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    # Drop streaming_subscription table
    op.drop_table('streaming_subscription')
    
    # Remove streaming_available column from film table
    op.drop_column('film', 'streaming_available')