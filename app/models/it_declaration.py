# from datetime import datetime
# from decimal import Decimal
# from enum import Enum as PyEnum

# from sqlalchemy import (
#     Boolean,
#     DateTime,
#     Enum,
#     ForeignKey,
#     Numeric,
#     String,
#     Text,
#     func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column

# from app.db.base import Base


# class DeclarationStatus(str, PyEnum):
#     accept = "accept"
#     reject = "reject"
#     pending = "pending"


# class ITDeclaration(Base):
#     __tablename__ = "it_declarations"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
#     declaration_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     section: Mapped[str] = mapped_column(String(30), nullable=False)
#     max_limit: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
#     amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
#     verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     status: Mapped[DeclarationStatus] = mapped_column(
#         Enum(DeclarationStatus, native_enum=False, length=20),
#         default=DeclarationStatus.pending,
#         nullable=False,
#         index=True,
#     )
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )


# class ITReturnRequest(Base):
#     __tablename__ = "it_return_requests"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     financial_year: Mapped[str | None] = mapped_column(String(20), nullable=True)
#     message: Mapped[str | None] = mapped_column(Text, nullable=True)
#     requested_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )
#     status: Mapped[str] = mapped_column(
#         String(20), default="pending", nullable=False
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )




from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.company import CompanyScopedMixin  # ✅


class DeclarationStatus(str, PyEnum):
    accept = "accept"
    reject = "reject"
    pending = "pending"


class ITDeclaration(Base, CompanyScopedMixin):  # ✅ Inherit mixin
    __tablename__ = "it_declarations"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
    declaration_name: Mapped[str] = mapped_column(String(150), nullable=False)
    section: Mapped[str] = mapped_column(String(30), nullable=False)
    max_limit: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[DeclarationStatus] = mapped_column(
        Enum(DeclarationStatus, native_enum=False, length=20),
        default=DeclarationStatus.pending,
        nullable=False,
        index=True,
    )
    created_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<ITDeclaration id={self.id} user={self.user_id} "
            f"company={self.company_id}>"
        )


class ITReturnRequest(Base, CompanyScopedMixin):  # ✅ Inherit mixin
    __tablename__ = "it_return_requests"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    financial_year: Mapped[str | None] = mapped_column(String(20), nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    requested_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<ITReturnRequest id={self.id} user={self.user_id} "
            f"company={self.company_id}>"
        )