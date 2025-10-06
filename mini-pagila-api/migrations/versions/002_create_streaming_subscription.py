"""Create streaming_subscription table

Revision ID: 002_create_streaming_subscription
Revises: 001_add_streaming_available
Create Date: 2025-09-30 10:01:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'x1y2z3'  # Short unique identifier
down_revision = 'a1b2c3'  # Points to first migration
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'streaming_subscription',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('plan_name', sa.String(), nullable=False),
        sa.Column('start_date', sa.DateTime(), nullable=False),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['customer_id'], ['customer.customer_id'], ),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    op.drop_table('streaming_subscription')