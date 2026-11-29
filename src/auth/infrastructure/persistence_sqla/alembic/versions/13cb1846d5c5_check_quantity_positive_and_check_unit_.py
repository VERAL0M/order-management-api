"""check_quantity_positive and check_unit_price_positive

Revision ID: 13cb1846d5c5
Revises: 671314a7fb48
Create Date: 2026-11-29 08:15:22.001000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '13cb1846d5c5'
down_revision: Union[str, None] = '671314a7fb48'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_order_items_check_unit_price_positive",
        "order_items",
        "unit_price > 0"
    )
    op.create_check_constraint(
        "ck_order_items_check_quantity_positive",
        "order_items",
        "quantity > 0"
    )



def downgrade() -> None:
    op.drop_constraint(
        "ck_order_items_check_unit_price_positive",
        "order_items",
        type_="check"
    )
    op.drop_constraint(
        "ck_order_items_check_quantity_positive",
        "order_items",
        type_="check"
        
    )


