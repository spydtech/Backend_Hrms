# # app/models/ticket.py
# from datetime import datetime

# from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class Ticket(Base):
#     __tablename__ = "tickets"
#     __table_args__ = (
#         Index("ix_ticket_status", "status"),
#         Index("ix_ticket_assigned", "assigned_to_id", "status"),
#         Index("ix_ticket_creator", "created_by_id"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     ticket_no: Mapped[str] = mapped_column(
#         String(20), unique=True, index=True, nullable=False
#     )

#     subject: Mapped[str] = mapped_column(String(200), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     category: Mapped[str] = mapped_column(
#         String(50), nullable=False, default="IT Support"
#     )
#     priority: Mapped[str] = mapped_column(
#         String(20), nullable=False, default="Medium"
#     )
#     status: Mapped[str] = mapped_column(
#         String(30), nullable=False, default="Pending", index=True
#     )

#     # Who opened it (employee)
#     created_by_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False,
#         index=True,
#     )
#     # HR who assigned it (optional — auto-assign possible)
#     assigned_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )
#     # Admin/staff who will resolve it
#     assigned_to_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )
#     resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
#     assigned_to = relationship("User", foreign_keys=[assigned_to_id], lazy="selectin")
#     assigned_by = relationship("User", foreign_keys=[assigned_by_id], lazy="selectin")

#     messages = relationship(
#         "TicketMessage",
#         back_populates="ticket",
#         cascade="all, delete-orphan",
#         order_by="TicketMessage.created_at",
#     )


# class TicketMessage(Base):
#     __tablename__ = "ticket_messages"
#     __table_args__ = (
#         Index("ix_ticket_msg_ticket", "ticket_id", "created_at"),
#         Index("ix_ticket_msg_unread", "ticket_id", "is_read"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     ticket_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("tickets.id", ondelete="CASCADE"),
#         nullable=False,
#         index=True,
#     )
#     sender_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False,
#         index=True,
#     )
#     content: Mapped[str] = mapped_column(Text, nullable=False)
#     is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )

#     ticket = relationship("Ticket", back_populates="messages")
#     sender = relationship("User", lazy="selectin")

#     def __repr__(self) -> str:
#         return f"<TicketMessage id={self.id} ticket={self.ticket_id} sender={self.sender_id}>"





# app/models/ticket.py
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin  # ✅


class Ticket(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "tickets"
    __table_args__ = (
        Index("ix_ticket_status", "status"),
        Index("ix_ticket_assigned", "assigned_to_id", "status"),
        Index("ix_ticket_creator", "created_by_id"),
        Index("ix_ticket_company_status", "company_id", "status"),  # ✅
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    # ticket_no is globally unique — but includes a company prefix so it's
    # naturally scoped. e.g. ACM-TIC-001 vs SPY-TIC-001.
    ticket_no: Mapped[str] = mapped_column(
        String(30), unique=True, index=True, nullable=False
    )

    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(
        String(50), nullable=False, default="IT Support"
    )
    priority: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Medium"
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="Pending", index=True
    )

    created_by_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assigned_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    assigned_to_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
    assigned_to = relationship("User", foreign_keys=[assigned_to_id], lazy="selectin")
    assigned_by = relationship("User", foreign_keys=[assigned_by_id], lazy="selectin")

    messages = relationship(
        "TicketMessage",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketMessage.created_at",
    )

    def __repr__(self) -> str:
        return f"<Ticket {self.ticket_no} company={self.company_id} status={self.status}>"


class TicketMessage(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "ticket_messages"
    __table_args__ = (
        Index("ix_ticket_msg_ticket", "ticket_id", "created_at"),
        Index("ix_ticket_msg_unread", "ticket_id", "is_read"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    ticket_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sender_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )

    ticket = relationship("Ticket", back_populates="messages")
    sender = relationship("User", lazy="selectin")

    def __repr__(self) -> str:
        return f"<TicketMessage id={self.id} ticket={self.ticket_id} sender={self.sender_id}>"