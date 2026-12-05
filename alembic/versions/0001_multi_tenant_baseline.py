"""multi-tenant baseline

Revision ID: 0001_multi_tenant_baseline
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = "0001_multi_tenant_baseline"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. companies
    op.create_table(
        "companies",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("slug", sa.String(64), nullable=False, unique=True, index=True),
        sa.Column("legal_name", sa.String(200)),
        sa.Column("logo_url", sa.String(500)),
        sa.Column("primary_color", sa.String(20), nullable=False, server_default="#3186ff"),
        sa.Column("primary_soft_color", sa.String(20), nullable=False, server_default="#dcf1ff"),
        sa.Column("primary_hover_color", sa.String(20), nullable=False, server_default="#1f6fe0"),
        sa.Column("timezone", sa.String(64), nullable=False, server_default="Asia/Kolkata"),
        sa.Column("currency", sa.String(8), nullable=False, server_default="INR"),
        sa.Column("country", sa.String(2), nullable=False, server_default="IN"),
        sa.Column("billing_email", sa.String(255)),
        sa.Column("billing_phone", sa.String(30)),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 2. subscription_plans
    op.create_table(
        "subscription_plans",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("code", sa.String(40), nullable=False, unique=True, index=True),
        sa.Column("description", sa.Text),
        sa.Column("price", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("currency", sa.String(8), nullable=False, server_default="INR"),
        sa.Column("interval", sa.String(16), nullable=False, server_default="monthly"),
        sa.Column("max_employees", sa.Integer, nullable=False, server_default="10"),
        sa.Column("max_admins", sa.Integer, nullable=False, server_default="2"),
        sa.Column("features", sa.JSON, nullable=False),
        sa.Column("trial_days", sa.Integer, nullable=False, server_default="14"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 3. company_subscriptions
    op.create_table(
        "company_subscriptions",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("company_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("companies.id", ondelete="CASCADE"),
                  nullable=False, unique=True, index=True),
        sa.Column("plan_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("subscription_plans.id"), nullable=False, index=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="trialing"),
        sa.Column("started_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("trial_ends_at", sa.Date),
        sa.Column("current_period_start", sa.Date, nullable=False),
        sa.Column("current_period_end", sa.Date, nullable=False),
        sa.Column("cancel_at_period_end", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("cancelled_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 4. invoices
    op.create_table(
        "invoices",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("number", sa.String(40), nullable=False, unique=True, index=True),
        sa.Column("company_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("subscription_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("company_subscriptions.id"), index=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="open"),
        sa.Column("currency", sa.String(8), nullable=False, server_default="INR"),
        sa.Column("subtotal", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("tax", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("total", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("amount_paid", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("line_items", sa.JSON, nullable=False),
        sa.Column("notes", sa.Text),
        sa.Column("issued_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("due_at", sa.Date),
        sa.Column("paid_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 5. payments
    op.create_table(
        "payments",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("invoice_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("company_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(8), nullable=False, server_default="INR"),
        sa.Column("method", sa.String(16), nullable=False, server_default="manual"),
        sa.Column("status", sa.String(16), nullable=False, server_default="succeeded"),
        sa.Column("reference", sa.String(120)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 6. activity_logs
    op.create_table(
        "activity_logs",
        sa.Column("id", mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column("company_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("companies.id", ondelete="SET NULL"), index=True),
        sa.Column("actor_id", mysql.BIGINT(unsigned=True),
                  sa.ForeignKey("users.id", ondelete="SET NULL"), index=True),
        sa.Column("module", sa.String(64), nullable=False, index=True),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("entity", sa.String(64)),
        sa.Column("entity_id", mysql.BIGINT(unsigned=True)),
        sa.Column("diff", sa.JSON, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        mysql_engine="InnoDB", mysql_charset="utf8mb4",
    )

    # 7. users.company_id
    op.add_column("users", sa.Column("company_id", mysql.BIGINT(unsigned=True), index=True))
    op.create_foreign_key("fk_users_company", "users", "companies",
                          ["company_id"], ["id"], ondelete="RESTRICT")

    # 8. Backfill: everything that exists today belongs to one default company.
    #    Adjust the slug/name as you like.
    op.execute("""
        INSERT INTO companies (name, slug, billing_email)
        VALUES ('SpydTech (Default)', 'spydtech', 'admin@spyd-tech.com')
    """)
    op.execute("UPDATE users SET company_id = (SELECT id FROM companies WHERE slug = 'spydtech') "
               "WHERE role != 'super_admin'")
    # Add company_id to every existing tenant table you have. List them explicitly:
    tenant_tables = [
        "employees", "attendance", "leave_applications", "leave_types",
        "holidays", "projects", "clients", "teams", "posts",
        "chat_messages", "tickets", "job_openings",
        # … add every tenant table
    ]
    for tbl in tenant_tables:
        op.execute(f"ALTER TABLE `{tbl}` ADD COLUMN company_id BIGINT UNSIGNED NULL, "
                   f"ADD INDEX ix_{tbl}_company (company_id), "
                   f"ADD CONSTRAINT fk_{tbl}_company FOREIGN KEY (company_id) "
                   f"REFERENCES companies(id) ON DELETE CASCADE")
        op.execute(f"UPDATE `{tbl}` SET company_id = "
                   f"(SELECT id FROM companies WHERE slug='spydtech')")
        op.execute(f"ALTER TABLE `{tbl}` MODIFY company_id BIGINT UNSIGNED NOT NULL")


def downgrade() -> None:
    # tenant tables — drop FK + column
    for tbl in ["employees", "attendance", "leave_applications", "leave_types",
                "holidays", "projects", "clients", "teams", "posts",
                "chat_messages", "tickets", "job_openings"]:
        op.drop_constraint(f"fk_{tbl}_company", tbl, type_="foreignkey")
        op.drop_index(f"ix_{tbl}_company", tbl)
        op.drop_column(tbl, "company_id")

    op.drop_constraint("fk_users_company", "users", type_="foreignkey")
    op.drop_index("ix_users_company_id", "users")
    op.drop_column("users", "company_id")

    op.drop_table("activity_logs")
    op.drop_table("payments")
    op.drop_table("invoices")
    op.drop_table("company_subscriptions")
    op.drop_table("subscription_plans")
    op.drop_table("companies")