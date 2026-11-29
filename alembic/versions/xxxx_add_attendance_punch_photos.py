# alembic/versions/xxxx_add_attendance_punch_photos.py
"""add attendance punch photos

Revision ID: xxxx
Revises: <previous>
Create Date: ...
"""
import sqlalchemy as sa
from alembic import op

revision = "xxxx"
down_revision = "<previous>"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("attendance", sa.Column("punch_in_photo", sa.String(500), nullable=True))
    op.add_column("attendance", sa.Column("punch_out_photo", sa.String(500), nullable=True))


def downgrade():
    op.drop_column("attendance", "punch_out_photo")
    op.drop_column("attendance", "punch_in_photo")