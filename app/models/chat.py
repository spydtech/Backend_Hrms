# # app/models/chat.py
# from datetime import datetime

# from sqlalchemy import (
#     Boolean,
#     DateTime,
#     ForeignKey,
#     Index,
#     String,
#     Text,
#     func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class ChatMessage(Base):
#     __tablename__ = "chat_messages"
#     __table_args__ = (
#         # Speeds up "history between A and B" queries (both directions)
#         Index("ix_chat_pair", "sender_id", "receiver_id"),
#         # Speeds up "unread count for A"
#         Index("ix_chat_unread", "receiver_id", "is_read"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )

#     sender_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     receiver_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )

#     content: Mapped[str | None] = mapped_column(Text, nullable=True)

#     # File attachment (optional — text messages leave these NULL)
#     file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
#     file_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

#     is_read: Mapped[bool] = mapped_column(
#         Boolean, default=False, nullable=False
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )

#     sender = relationship("User", foreign_keys=[sender_id], lazy="selectin")
#     receiver = relationship("User", foreign_keys=[receiver_id], lazy="selectin")

#     def __repr__(self) -> str:
#         return (
#             f"<ChatMessage id={self.id} from={self.sender_id} "
#             f"to={self.receiver_id} read={self.is_read}>"
#         )



# # app/models/chat.py
# from datetime import datetime

# from sqlalchemy import (
#     Boolean,
#     DateTime,
#     ForeignKey,
#     Index,
#     String,
#     Text,
#     func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class ChatMessage(Base):
#     __tablename__ = "chat_messages"
#     __table_args__ = (
#         Index("ix_chat_pair", "sender_id", "receiver_id"),
#         Index("ix_chat_unread", "receiver_id", "is_read"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )

#     sender_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     receiver_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )

#     content: Mapped[str | None] = mapped_column(Text, nullable=True)
#     file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
#     file_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

#     is_read: Mapped[bool] = mapped_column(
#         Boolean, default=False, nullable=False
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )

#     sender = relationship("User", foreign_keys=[sender_id], lazy="selectin")
#     receiver = relationship("User", foreign_keys=[receiver_id], lazy="selectin")

#     def __repr__(self) -> str:
#         return (
#             f"<ChatMessage id={self.id} from={self.sender_id} "
#             f"to={self.receiver_id} read={self.is_read}>"
#         )


# class ChatPresence(Base):
#     """Lightweight last-seen tracker used to compute online/offline."""

#     __tablename__ = "chat_presence"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         primary_key=True,
#     )
#     last_seen_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )

#     def __repr__(self) -> str:
#         return f"<ChatPresence user={self.user_id} last_seen={self.last_seen_at}>"




# app/models/chat.py — full replacement
from datetime import datetime
from sqlalchemy import (
    Boolean, DateTime, ForeignKey, Index, Integer, String, Text, func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    __table_args__ = (
        Index("ix_chat_pair", "sender_id", "receiver_id"),
        Index("ix_chat_unread", "receiver_id", "is_read"),
        Index("ix_chat_group", "group_id"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    sender_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
        index=True, nullable=False,
    )
    receiver_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
        index=True, nullable=True,
    )
    group_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("chat_groups.id", ondelete="CASCADE"),
        index=True, nullable=True,
    )

    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )

    sender = relationship("User", foreign_keys=[sender_id], lazy="selectin")
    receiver = relationship("User", foreign_keys=[receiver_id], lazy="selectin")
    group = relationship("ChatGroup", lazy="selectin")


class ChatPresence(Base):
    __tablename__ = "chat_presence"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )


class ChatGroup(Base):
    __tablename__ = "chat_groups"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    members = relationship(
        "ChatGroupMember", back_populates="group",
        cascade="all, delete-orphan", lazy="selectin",
    )


class ChatGroupMember(Base):
    __tablename__ = "chat_group_members"
    __table_args__ = (
        Index("ix_group_member", "group_id", "user_id", unique=True),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    group_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("chat_groups.id", ondelete="CASCADE"),
        index=True, nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
        index=True, nullable=False,
    )
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    group = relationship("ChatGroup", back_populates="members", lazy="selectin")
    user = relationship("User", lazy="selectin")


class CallLog(Base):
    __tablename__ = "chat_call_logs"
    __table_args__ = (
        Index("ix_call_owner", "owner_id", "started_at"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    owner_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
        index=True, nullable=False,
    )
    peer_user_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    group_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("chat_groups.id", ondelete="SET NULL"),
        nullable=True,
    )
    call_type: Mapped[str] = mapped_column(String(20), nullable=False)  # audio|video
    direction: Mapped[str] = mapped_column(String(10), nullable=False)  # in|out
    outcome: Mapped[str] = mapped_column(String(20), nullable=False)    # completed|missed|rejected|failed
    started_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_sec: Mapped[int] = mapped_column(Integer, default=0, nullable=False)