# # app/models/post.py
# from datetime import datetime

# from sqlalchemy import (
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


# class Post(Base):
#     __tablename__ = "posts"
#     __table_args__ = (
#         Index("ix_posts_created", "created_at"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     author_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     content: Mapped[str | None] = mapped_column(Text, nullable=True)
#     image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     author = relationship("User", lazy="selectin")
#     likes = relationship(
#         "PostLike", back_populates="post", cascade="all, delete-orphan"
#     )
#     comments = relationship(
#         "PostComment", back_populates="post", cascade="all, delete-orphan"
#     )

#     def __repr__(self) -> str:
#         return f"<Post id={self.id} author={self.author_id}>"


# class PostLike(Base):
#     __tablename__ = "post_likes"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     post_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("posts.id", ondelete="CASCADE"),
#         primary_key=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         primary_key=True,
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )

#     post = relationship("Post", back_populates="likes")


# class PostComment(Base):
#     __tablename__ = "post_comments"
#     __table_args__ = (
#         Index("ix_post_comments_post", "post_id", "created_at"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     post_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("posts.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     author_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     content: Mapped[str] = mapped_column(Text, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )

#     post = relationship("Post", back_populates="comments")
#     author = relationship("User", lazy="selectin")

#     def __repr__(self) -> str:
#         return f"<PostComment id={self.id} post={self.post_id}>"


# # app/models/post.py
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


# class Post(Base):
#     __tablename__ = "posts"
#     __table_args__ = (
#         Index("ix_posts_created", "created_at"),
#         Index("ix_posts_auto", "is_auto", "auto_type", "auto_target_user_id"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     author_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     content: Mapped[str | None] = mapped_column(Text, nullable=True)
#     image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     # Auto-post markers — used to dedupe scheduled posts (birthdays etc.)
#     is_auto: Mapped[bool] = mapped_column(
#         Boolean, default=False, nullable=False
#     )
#     auto_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
#     auto_target_user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False, index=True
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     author = relationship(
#         "User",
#         foreign_keys=[author_id],
#         lazy="selectin",
#     )
#     auto_target_user = relationship(
#         "User",
#         foreign_keys=[auto_target_user_id],
#         lazy="selectin",
#     )
#     likes = relationship(
#         "PostLike", back_populates="post", cascade="all, delete-orphan"
#     )
#     comments = relationship(
#         "PostComment", back_populates="post", cascade="all, delete-orphan"
#     )

#     def __repr__(self) -> str:
#         return (
#             f"<Post id={self.id} author={self.author_id} "
#             f"auto={self.is_auto}>"
#         )


# class PostLike(Base):
#     __tablename__ = "post_likes"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     post_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("posts.id", ondelete="CASCADE"),
#         primary_key=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         primary_key=True,
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )

#     post = relationship("Post", back_populates="likes")


# class PostComment(Base):
#     __tablename__ = "post_comments"
#     __table_args__ = (
#         Index("ix_post_comments_post", "post_id", "created_at"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     post_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("posts.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     author_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     content: Mapped[str] = mapped_column(Text, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )

#     post = relationship("Post", back_populates="comments")
#     author = relationship("User", lazy="selectin")

#     def __repr__(self) -> str:
#         return f"<PostComment id={self.id} post={self.post_id}>"



# app/models/post.py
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
from app.models.company import CompanyScopedMixin  # ✅ Import mixin


class Post(Base, CompanyScopedMixin):  # ✅ Inherit mixin
    __tablename__ = "posts"
    __table_args__ = (
        Index("ix_posts_created", "created_at"),
        Index("ix_posts_auto", "is_auto", "auto_type", "auto_target_user_id"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    author_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Auto-post markers — used to dedupe scheduled posts (birthdays etc.)
    is_auto: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    auto_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    auto_target_user_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    author = relationship(
        "User",
        foreign_keys=[author_id],
        lazy="selectin",
    )
    auto_target_user = relationship(
        "User",
        foreign_keys=[auto_target_user_id],
        lazy="selectin",
    )
    likes = relationship(
        "PostLike", back_populates="post", cascade="all, delete-orphan"
    )
    comments = relationship(
        "PostComment", back_populates="post", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<Post id={self.id} author={self.author_id} "
            f"company={self.company_id} auto={self.is_auto}>"
        )


class PostLike(Base):
    """
    Likes are always scoped through `Post.company_id` — no need for their
    own company_id column. The composite PK (post_id, user_id) + the FK
    cascade already prevent leakage.
    """

    __tablename__ = "post_likes"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    post_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    post = relationship("Post", back_populates="likes")


class PostComment(Base, CompanyScopedMixin):  # ✅ Comments are company-scoped too
    __tablename__ = "post_comments"
    __table_args__ = (
        Index("ix_post_comments_post", "post_id", "created_at"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    post_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    post = relationship("Post", back_populates="comments")
    author = relationship("User", lazy="selectin")

    def __repr__(self) -> str:
        return f"<PostComment id={self.id} post={self.post_id}>"