# # app/models/notification.py
# from datetime import datetime
# from enum import Enum as PyEnum

# from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class NotificationType(str, PyEnum):
#     # HR-facing (recipient = HR / admin)
#     leave_request = "leave_request"
#     it_declaration = "it_declaration"
#     new_employee = "new_employee"
#     broadcast = "broadcast"

#     # Employee-facing (recipient = employee)
#     leave_approved = "leave_approved"
#     leave_rejected = "leave_rejected"
#     leave_cancelled = "leave_cancelled"
#     chat_message = "chat_message"
#     project_update = "project_update"
#     new_post = "new_post"
#     new_event = "new_event"
#     new_holiday = "new_holiday"
#     compensation_update = "compensation_update"

#     # System
#     system = "system"


# class Notification(Base):
#     __tablename__ = "notifications"
#     __table_args__ = (
#         Index("ix_notif_user_unread", "user_id", "is_read"),
#         Index("ix_notif_user_created", "user_id", "created_at"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )

#     # Recipient
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False,
#         index=True,
#     )
#     # Who triggered it (None = system)
#     actor_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     type: Mapped[NotificationType] = mapped_column(
#         String(40), nullable=False, index=True
#     )
#     title: Mapped[str] = mapped_column(String(200), nullable=False)
#     body: Mapped[str | None] = mapped_column(Text, nullable=True)
#     link: Mapped[str | None] = mapped_column(String(300), nullable=True)
#     related_id: Mapped[int | None] = mapped_column(BIGINT(unsigned=True), nullable=True)

#     is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )

#     user = relationship("User", foreign_keys=[user_id], lazy="selectin")
#     actor = relationship("User", foreign_keys=[actor_id], lazy="selectin")

#     def __repr__(self) -> str:
#         return (
#             f"<Notification id={self.id} user={self.user_id} "
#             f"type={self.type} read={self.is_read}>"
#         )




# app/models/notification.py
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class NotificationType(str, PyEnum):
    # HR-facing (recipient = HR / admin)
    leave_request = "leave_request"
    it_declaration = "it_declaration"
    new_employee = "new_employee"
    broadcast = "broadcast"

    # Employee-facing (recipient = employee)
    leave_approved = "leave_approved"
    leave_rejected = "leave_rejected"
    leave_cancelled = "leave_cancelled"
    chat_message = "chat_message"
    project_update = "project_update"
    new_post = "new_post"
    new_event = "new_event"
    new_holiday = "new_holiday"
    compensation_update = "compensation_update"

    # System
    system = "system"


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notif_user_unread", "user_id", "is_read"),
        Index("ix_notif_user_created", "user_id", "created_at"),
        Index("ix_notif_company_created", "company_id", "created_at"),  # ✅
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )

    # ✅ Company this notification belongs to (nullable for legacy rows)
    company_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    # Recipient
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Who triggered it (None = system)
    actor_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    type: Mapped[NotificationType] = mapped_column(
        String(40), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    link: Mapped[str | None] = mapped_column(String(300), nullable=True)
    related_id: Mapped[int | None] = mapped_column(BIGINT(unsigned=True), nullable=True)

    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    user = relationship("User", foreign_keys=[user_id], lazy="selectin")
    actor = relationship("User", foreign_keys=[actor_id], lazy="selectin")

    def __repr__(self) -> str:
        return (
            f"<Notification id={self.id} company={self.company_id} "
            f"user={self.user_id} type={self.type} read={self.is_read}>"
        )