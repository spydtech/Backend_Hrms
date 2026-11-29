"""add todos table (company scoped)

Revision ID: xxxx
Revises: <your-latest-rev>
Create Date: 2025-01-01 00:00:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = "xxxx"
down_revision = "<your-latest-rev>"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "todos",
        sa.Column(
            "id",
            mysql.BIGINT(unsigned=True),
            primary_key=True,
            autoincrement=True,
            nullable=False,
        ),
        sa.Column(
            "company_id",
            mysql.BIGINT(unsigned=True),
            sa.ForeignKey("companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            mysql.BIGINT(unsigned=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "project_id",
            mysql.BIGINT(unsigned=True),
            sa.ForeignKey("projects.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column(
            "done",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "sort_order",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        mysql_engine="InnoDB",
        mysql_charset="utf8mb4",
    )

    op.create_index("ix_todos_company_id", "todos", ["company_id"])
    op.create_index("ix_todos_user_id", "todos", ["user_id"])
    op.create_index("ix_todos_project_id", "todos", ["project_id"])
    op.create_index("ix_todos_company_user", "todos", ["company_id", "user_id"])
    op.create_index(
        "ix_todos_company_user_done", "todos", ["company_id", "user_id", "done"]
    )
    op.create_index(
        "ix_todos_company_project", "todos", ["company_id", "project_id"]
    )


def downgrade():
    op.drop_index("ix_todos_company_project", table_name="todos")
    op.drop_index("ix_todos_company_user_done", table_name="todos")
    op.drop_index("ix_todos_company_user", table_name="todos")
    op.drop_index("ix_todos_project_id", table_name="todos")
    op.drop_index("ix_todos_user_id", table_name="todos")
    op.drop_index("ix_todos_company_id", table_name="todos")
    op.drop_table("todos")