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



# app/models/chat.py
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    __table_args__ = (
        Index("ix_chat_pair", "sender_id", "receiver_id"),
        Index("ix_chat_unread", "receiver_id", "is_read"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )

    sender_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    receiver_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

    is_read: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )

    sender = relationship("User", foreign_keys=[sender_id], lazy="selectin")
    receiver = relationship("User", foreign_keys=[receiver_id], lazy="selectin")

    def __repr__(self) -> str:
        return (
            f"<ChatMessage id={self.id} from={self.sender_id} "
            f"to={self.receiver_id} read={self.is_read}>"
        )


class ChatPresence(Base):
    """Lightweight last-seen tracker used to compute online/offline."""

    __tablename__ = "chat_presence"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )

    def __repr__(self) -> str:
        return f"<ChatPresence user={self.user_id} last_seen={self.last_seen_at}>"