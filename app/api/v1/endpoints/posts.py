# # app/api/v1/endpoints/posts.py
# import uuid
# from pathlib import Path

# from fastapi import (
#     APIRouter,
#     File,
#     Form,
#     HTTPException,
#     Request,
#     UploadFile,
#     status,
# )
# from sqlalchemy import func, select
# from sqlalchemy.orm import selectinload

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.post import Post, PostComment, PostLike
# from app.models.user import User
# from app.schemas.post import CommentCreate, CommentRead, PostRead

# router = APIRouter(prefix="/posts", tags=["posts"])

# UPLOAD_DIR = Path("uploads/posts")
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
# ALLOWED_IMAGE_TYPES = {
#     "image/jpeg",
#     "image/png",
#     "image/gif",
#     "image/webp",
# }
# ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


# def _author_dict(user: User) -> dict:
#     return {
#         "id": user.id,
#         "name": user.name,
#         "role": (
#             user.role.value if hasattr(user.role, "value") else str(user.role)
#         ),
#         "profile_image": user.profile_image,
#     }


# async def _serialize_posts(
#     session, posts: list[Post], current_user_id: int
# ) -> list[dict]:
#     if not posts:
#         return []
#     post_ids = [p.id for p in posts]

#     like_res = await session.execute(
#         select(PostLike.post_id, func.count())
#         .where(PostLike.post_id.in_(post_ids))
#         .group_by(PostLike.post_id)
#     )
#     like_counts = {pid: int(cnt) for pid, cnt in like_res.all()}

#     comment_res = await session.execute(
#         select(PostComment.post_id, func.count())
#         .where(PostComment.post_id.in_(post_ids))
#         .group_by(PostComment.post_id)
#     )
#     comment_counts = {pid: int(cnt) for pid, cnt in comment_res.all()}

#     my_like_res = await session.execute(
#         select(PostLike.post_id).where(
#             PostLike.post_id.in_(post_ids),
#             PostLike.user_id == current_user_id,
#         )
#     )
#     my_likes = {r[0] for r in my_like_res.all()}

#     return [
#         {
#             "id": p.id,
#             "content": p.content,
#             "image_url": p.image_url,
#             "author": _author_dict(p.author),
#             "likes_count": like_counts.get(p.id, 0),
#             "comments_count": comment_counts.get(p.id, 0),
#             "liked_by_me": p.id in my_likes,
#             "is_mine": p.author_id == current_user_id,
#             "created_at": p.created_at,
#         }
#         for p in posts
#     ]


# # ---------------------------------------------------------------------------
# # FEED
# # ---------------------------------------------------------------------------
# @router.get("", response_model=list[PostRead])
# async def list_posts(
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = 50,
#     offset: int = 0,
# ):
#     limit = max(1, min(limit, 100))
#     offset = max(0, offset)

#     result = await session.execute(
#         select(Post)
#         .options(selectinload(Post.author))
#         .order_by(Post.created_at.desc())
#         .limit(limit)
#         .offset(offset)
#     )
#     posts = result.scalars().all()
#     return await _serialize_posts(session, posts, current_user.id)


# # ---------------------------------------------------------------------------
# # CREATE
# # ---------------------------------------------------------------------------
# @router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
# async def create_post(
#     request: Request,
#     session: DbSession,
#     current_user: CurrentUser,
#     content: str | None = Form(None),
#     image: UploadFile | None = File(None),
# ):
#     text = (content or "").strip() or None
#     if not text and not image:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Post must have either text or an image",
#         )

#     image_url = None
#     if image:
#         ext = Path(image.filename or "").suffix.lower()
#         if ext not in ALLOWED_EXTENSIONS:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"Unsupported image type '{ext}'",
#             )
#         if image.content_type and image.content_type not in ALLOWED_IMAGE_TYPES:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=(
#                     f"Unsupported image content-type "
#                     f"'{image.content_type}'"
#                 ),
#             )

#         unique_filename = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_DIR / unique_filename

#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await image.read(512 * 1024):
#                     size += len(chunk)
#                     if size > MAX_IMAGE_SIZE:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(
#                             status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
#                             detail=(
#                                 f"Image exceeds "
#                                 f"{MAX_IMAGE_SIZE // (1024 * 1024)} MB"
#                             ),
#                         )
#                     buffer.write(chunk)
#         except HTTPException:
#             raise
#         except Exception as exc:
#             dest.unlink(missing_ok=True)
#             raise HTTPException(
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 detail=f"Upload failed: {exc}",
#             )
#         finally:
#             await image.close()

#         base = str(request.base_url).rstrip("/")
#         image_url = f"{base}/uploads/posts/{unique_filename}"

#     post = Post(
#         author_id=current_user.id,
#         content=text,
#         image_url=image_url,
#     )
#     session.add(post)
#     await session.commit()
#     await session.refresh(post, ["author"])

#     serialized = await _serialize_posts(session, [post], current_user.id)
#     return serialized[0]


# # ---------------------------------------------------------------------------
# # DELETE (own post only)
# # ---------------------------------------------------------------------------
# @router.delete("/{post_id}", status_code=status.HTTP_200_OK)
# async def delete_post(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     post = await session.get(Post, post_id)
#     if not post:
#         raise NotFoundError("Post not found")
#     if post.author_id != current_user.id:
#         raise ForbiddenError("You can only delete your own posts")

#     if post.image_url:
#         try:
#             fname = post.image_url.rsplit("/", 1)[-1]
#             (UPLOAD_DIR / fname).unlink(missing_ok=True)
#         except Exception:
#             pass

#     await session.delete(post)
#     await session.commit()
#     return {"success": True}


# # ---------------------------------------------------------------------------
# # LIKE / UNLIKE
# # ---------------------------------------------------------------------------
# @router.post("/{post_id}/like", response_model=PostRead)
# async def toggle_like(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     post = await session.execute(
#         select(Post)
#         .options(selectinload(Post.author))
#         .where(Post.id == post_id)
#     )
#     post = post.scalar_one_or_none()
#     if not post:
#         raise NotFoundError("Post not found")

#     existing = await session.get(PostLike, (post_id, current_user.id))
#     if existing:
#         await session.delete(existing)
#     else:
#         session.add(PostLike(post_id=post_id, user_id=current_user.id))
#     await session.commit()

#     serialized = await _serialize_posts(session, [post], current_user.id)
#     return serialized[0]


# # ---------------------------------------------------------------------------
# # COMMENTS
# # ---------------------------------------------------------------------------
# @router.get("/{post_id}/comments", response_model=list[CommentRead])
# async def list_comments(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     exists = await session.get(Post, post_id)
#     if not exists:
#         raise NotFoundError("Post not found")

#     result = await session.execute(
#         select(PostComment)
#         .options(selectinload(PostComment.author))
#         .where(PostComment.post_id == post_id)
#         .order_by(PostComment.created_at.asc())
#     )
#     comments = result.scalars().all()

#     return [
#         {
#             "id": c.id,
#             "content": c.content,
#             "author": _author_dict(c.author),
#             "created_at": c.created_at,
#         }
#         for c in comments
#     ]


# @router.post(
#     "/{post_id}/comments",
#     response_model=CommentRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def add_comment(
#     post_id: int,
#     payload: CommentCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     exists = await session.get(Post, post_id)
#     if not exists:
#         raise NotFoundError("Post not found")

#     comment = PostComment(
#         post_id=post_id,
#         author_id=current_user.id,
#         content=payload.content.strip(),
#     )
#     session.add(comment)
#     await session.commit()
#     await session.refresh(comment, ["author"])

#     return {
#         "id": comment.id,
#         "content": comment.content,
#         "author": _author_dict(comment.author),
#         "created_at": comment.created_at,
#     }


# @router.delete(
#     "/{post_id}/comments/{comment_id}",
#     status_code=status.HTTP_200_OK,
# )
# async def delete_comment(
#     post_id: int,
#     comment_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     comment = await session.get(PostComment, comment_id)
#     if not comment or comment.post_id != post_id:
#         raise NotFoundError("Comment not found")
#     if comment.author_id != current_user.id:
#         raise ForbiddenError("You can only delete your own comments")
#     await session.delete(comment)
#     await session.commit()
#     return {"success": True}



# # app/api/v1/endpoints/posts.py
# import uuid
# from pathlib import Path
# from app.models.notification import NotificationType
# from app.services.notification_service import notify_all_except

# from fastapi import (
#     APIRouter,
#     File,
#     Form,
#     HTTPException,
#     Request,
#     UploadFile,
#     status,
# )
# from sqlalchemy import func, select
# from sqlalchemy.orm import selectinload

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.post import Post, PostComment, PostLike
# from app.models.user import User
# from app.schemas.post import CommentCreate, CommentRead, PostRead

# router = APIRouter(prefix="/posts", tags=["posts"])

# UPLOAD_DIR = Path("uploads/posts")
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# MAX_IMAGE_SIZE = 10 * 1024 * 1024
# ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
# ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


# def _author_dict(user: User) -> dict:
#     return {
#         "id": user.id,
#         "name": user.name,
#         "role": (
#             user.role.value if hasattr(user.role, "value") else str(user.role)
#         ),
#         "profile_image": user.profile_image,
#     }


# async def _serialize_posts(
#     session, posts: list[Post], current_user_id: int
# ) -> list[dict]:
#     if not posts:
#         return []
#     post_ids = [p.id for p in posts]

#     like_res = await session.execute(
#         select(PostLike.post_id, func.count())
#         .where(PostLike.post_id.in_(post_ids))
#         .group_by(PostLike.post_id)
#     )
#     like_counts = {pid: int(cnt) for pid, cnt in like_res.all()}

#     comment_res = await session.execute(
#         select(PostComment.post_id, func.count())
#         .where(PostComment.post_id.in_(post_ids))
#         .group_by(PostComment.post_id)
#     )
#     comment_counts = {pid: int(cnt) for pid, cnt in comment_res.all()}

#     my_like_res = await session.execute(
#         select(PostLike.post_id).where(
#             PostLike.post_id.in_(post_ids),
#             PostLike.user_id == current_user_id,
#         )
#     )
#     my_likes = {r[0] for r in my_like_res.all()}

#     return [
#         {
#             "id": p.id,
#             "content": p.content,
#             "image_url": p.image_url,
#             "author": _author_dict(p.author),
#             "likes_count": like_counts.get(p.id, 0),
#             "comments_count": comment_counts.get(p.id, 0),
#             "liked_by_me": p.id in my_likes,
#             "is_mine": p.author_id == current_user_id,
#             "is_auto": bool(p.is_auto),
#             "auto_type": p.auto_type,
#             "created_at": p.created_at,
#         }
#         for p in posts
#     ]


# # ---------------------------------------------------------------------------
# # FEED
# # ---------------------------------------------------------------------------
# @router.get("", response_model=list[PostRead])
# async def list_posts(
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = 50,
#     offset: int = 0,
# ):
#     limit = max(1, min(limit, 100))
#     offset = max(0, offset)

#     result = await session.execute(
#         select(Post)
#         .options(selectinload(Post.author))
#         .order_by(Post.created_at.desc())
#         .limit(limit)
#         .offset(offset)
#     )
#     posts = result.scalars().all()
#     return await _serialize_posts(session, posts, current_user.id)


# # ---------------------------------------------------------------------------
# # CREATE
# # ---------------------------------------------------------------------------
# @router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
# async def create_post(
#     request: Request,
#     session: DbSession,
#     current_user: CurrentUser,
#     content: str | None = Form(None),
#     image: UploadFile | None = File(None),
# ):
#     text = (content or "").strip() or None
#     if not text and not image:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Post must have either text or an image",
#         )

#     image_url = None
#     if image:
#         ext = Path(image.filename or "").suffix.lower()
#         if ext not in ALLOWED_EXTENSIONS:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"Unsupported image type '{ext}'",
#             )
#         if image.content_type and image.content_type not in ALLOWED_IMAGE_TYPES:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=(
#                     f"Unsupported image content-type "
#                     f"'{image.content_type}'"
#                 ),
#             )

#         unique_filename = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_DIR / unique_filename

#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await image.read(512 * 1024):
#                     size += len(chunk)
#                     if size > MAX_IMAGE_SIZE:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(
#                             status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
#                             detail=(
#                                 f"Image exceeds "
#                                 f"{MAX_IMAGE_SIZE // (1024 * 1024)} MB"
#                             ),
#                         )
#                     buffer.write(chunk)
#         except HTTPException:
#             raise
#         except Exception as exc:
#             dest.unlink(missing_ok=True)
#             raise HTTPException(
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 detail=f"Upload failed: {exc}",
#             )
#         finally:
#             await image.close()

#         base = str(request.base_url).rstrip("/")
#         image_url = f"{base}/uploads/posts/{unique_filename}"

#     # post = Post(
#     #     author_id=current_user.id,
#     #     content=text,
#     #     image_url=image_url,
#     #     is_auto=False,
#     # )
#     # session.add(post)
#     # await session.commit()

#     # # ── FIX: refresh ALL attributes (not just `author`), otherwise
#     # #    `p.created_at` / `p.id` / `p.content` stay expired → MissingGreenlet
#     # await session.refresh(post)

#     # serialized = await _serialize_posts(session, [post], current_user.id)
#     # return serialized[0]

#     post = Post(
#         author_id=current_user.id,
#         content=text,
#         image_url=image_url,
#         is_auto=False,
#     )
#     session.add(post)
#     await session.flush()

#     await notify_all_except(
#         session,
#         exclude_user_id=current_user.id,
#         type_=NotificationType.new_post,
#         title=f"{current_user.name} shared a new post",
#         body=(text[:120] if text else "📷 Image"),
#         link="/feed",
#         related_id=post.id,
#         actor_id=current_user.id,
#     )

#     await session.commit()
#     await session.refresh(post)

#     serialized = await _serialize_posts(session, [post], current_user.id)
#     return serialized[0]
# # ---------------------------------------------------------------------------
# # DELETE
# # ---------------------------------------------------------------------------
# @router.delete("/{post_id}", status_code=status.HTTP_200_OK)
# async def delete_post(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     post = await session.get(Post, post_id)
#     if not post:
#         raise NotFoundError("Post not found")
#     if post.author_id != current_user.id:
#         raise ForbiddenError("You can only delete your own posts")

#     if post.image_url:
#         try:
#             fname = post.image_url.rsplit("/", 1)[-1]
#             (UPLOAD_DIR / fname).unlink(missing_ok=True)
#         except Exception:
#             pass

#     await session.delete(post)
#     await session.commit()
#     return {"success": True}


# # ---------------------------------------------------------------------------
# # LIKE / UNLIKE
# # ---------------------------------------------------------------------------
# @router.post("/{post_id}/like", response_model=PostRead)
# async def toggle_like(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     post = await session.execute(
#         select(Post)
#         .options(selectinload(Post.author))
#         .where(Post.id == post_id)
#     )
#     post = post.scalar_one_or_none()
#     if not post:
#         raise NotFoundError("Post not found")

#     existing = await session.get(PostLike, (post_id, current_user.id))
#     if existing:
#         await session.delete(existing)
#     else:
#         session.add(PostLike(post_id=post_id, user_id=current_user.id))
#     await session.commit()

#     serialized = await _serialize_posts(session, [post], current_user.id)
#     return serialized[0]


# # ---------------------------------------------------------------------------
# # COMMENTS
# # ---------------------------------------------------------------------------
# @router.get("/{post_id}/comments", response_model=list[CommentRead])
# async def list_comments(
#     post_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     exists = await session.get(Post, post_id)
#     if not exists:
#         raise NotFoundError("Post not found")

#     result = await session.execute(
#         select(PostComment)
#         .options(selectinload(PostComment.author))
#         .where(PostComment.post_id == post_id)
#         .order_by(PostComment.created_at.asc())
#     )
#     comments = result.scalars().all()

#     return [
#         {
#             "id": c.id,
#             "content": c.content,
#             "author": _author_dict(c.author),
#             "created_at": c.created_at,
#         }
#         for c in comments
#     ]


# @router.post(
#     "/{post_id}/comments",
#     response_model=CommentRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def add_comment(
#     post_id: int,
#     payload: CommentCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     exists = await session.get(Post, post_id)
#     if not exists:
#         raise NotFoundError("Post not found")

#     comment = PostComment(
#         post_id=post_id,
#         author_id=current_user.id,
#         content=payload.content.strip(),
#     )
#     session.add(comment)
#     await session.commit()

#     # ── FIX: refresh ALL attributes so created_at / id / content / author
#     #    are populated without triggering lazy loads in the response dict
#     await session.refresh(comment)

#     return {
#         "id": comment.id,
#         "content": comment.content,
#         "author": _author_dict(comment.author),
#         "created_at": comment.created_at,
#     }


# @router.delete(
#     "/{post_id}/comments/{comment_id}",
#     status_code=status.HTTP_200_OK,
# )
# async def delete_comment(
#     post_id: int,
#     comment_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     comment = await session.get(PostComment, comment_id)
#     if not comment or comment.post_id != post_id:
#         raise NotFoundError("Comment not found")
#     if comment.author_id != current_user.id:
#         raise ForbiddenError("You can only delete your own comments")
#     await session.delete(comment)
#     await session.commit()
#     return {"success": True}


# app/api/v1/endpoints/posts.py
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅
from app.exceptions import ForbiddenError, NotFoundError
from app.models.notification import NotificationType
from app.models.post import Post, PostComment, PostLike
from app.models.user import User
from app.schemas.post import CommentCreate, CommentRead, PostRead
from app.services.notification_service import notify_many  # ✅ Use notify_many

router = APIRouter(prefix="/posts", tags=["posts"])

UPLOAD_DIR = Path("uploads/posts")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_IMAGE_SIZE = 10 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def _author_dict(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "role": (
            user.role.value if hasattr(user.role, "value") else str(user.role)
        ),
        "profile_image": user.profile_image,
    }


async def _serialize_posts(
    session, posts: list[Post], current_user_id: int
) -> list[dict]:
    if not posts:
        return []
    post_ids = [p.id for p in posts]

    like_res = await session.execute(
        select(PostLike.post_id, func.count())
        .where(PostLike.post_id.in_(post_ids))
        .group_by(PostLike.post_id)
    )
    like_counts = {pid: int(cnt) for pid, cnt in like_res.all()}

    comment_res = await session.execute(
        select(PostComment.post_id, func.count())
        .where(PostComment.post_id.in_(post_ids))
        .group_by(PostComment.post_id)
    )
    comment_counts = {pid: int(cnt) for pid, cnt in comment_res.all()}

    my_like_res = await session.execute(
        select(PostLike.post_id).where(
            PostLike.post_id.in_(post_ids),
            PostLike.user_id == current_user_id,
        )
    )
    my_likes = {r[0] for r in my_like_res.all()}

    return [
        {
            "id": p.id,
            "content": p.content,
            "image_url": p.image_url,
            "author": _author_dict(p.author),
            "likes_count": like_counts.get(p.id, 0),
            "comments_count": comment_counts.get(p.id, 0),
            "liked_by_me": p.id in my_likes,
            "is_mine": p.author_id == current_user_id,
            "is_auto": bool(p.is_auto),
            "auto_type": p.auto_type,
            "created_at": p.created_at,
        }
        for p in posts
    ]


async def _get_company_user_ids(session, company_id: int) -> list[int]:
    """All user IDs in the given company (for scoped notifications)."""
    res = await session.execute(
        select(User.id).where(
            User.company_id == company_id,
            User.is_active == True,  # noqa: E712
        )
    )
    return [row[0] for row in res.all()]


# ---------------------------------------------------------------------------
# FEED
# ---------------------------------------------------------------------------
@router.get("", response_model=list[PostRead])
async def list_posts(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    limit: int = 50,
    offset: int = 0,
):
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    result = await session.execute(
        select(Post)
        .where(Post.company_id == company.id)  # ✅
        .options(selectinload(Post.author))
        .order_by(Post.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    posts = result.scalars().all()
    return await _serialize_posts(session, posts, current_user.id)


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
@router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
async def create_post(
    request: Request,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    content: str | None = Form(None),
    image: UploadFile | None = File(None),
):
    text = (content or "").strip() or None
    if not text and not image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Post must have either text or an image",
        )

    image_url = None
    if image:
        ext = Path(image.filename or "").suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported image type '{ext}'",
            )
        if image.content_type and image.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Unsupported image content-type "
                    f"'{image.content_type}'"
                ),
            )

        unique_filename = f"{uuid.uuid4().hex}{ext}"
        dest = UPLOAD_DIR / unique_filename

        size = 0
        try:
            with dest.open("wb") as buffer:
                while chunk := await image.read(512 * 1024):
                    size += len(chunk)
                    if size > MAX_IMAGE_SIZE:
                        buffer.close()
                        dest.unlink(missing_ok=True)
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=(
                                f"Image exceeds "
                                f"{MAX_IMAGE_SIZE // (1024 * 1024)} MB"
                            ),
                        )
                    buffer.write(chunk)
        except HTTPException:
            raise
        except Exception as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Upload failed: {exc}",
            )
        finally:
            await image.close()

        base = str(request.base_url).rstrip("/")
        image_url = f"{base}/uploads/posts/{unique_filename}"

    post = Post(
        author_id=current_user.id,
        content=text,
        image_url=image_url,
        is_auto=False,
        company_id=company.id,  # ✅
    )
    session.add(post)
    await session.flush()

    # ✅ Notify only members of the same company (excluding the author)
    company_user_ids = await _get_company_user_ids(session, company.id)
    if company_user_ids:
        await notify_many(
            session,
            user_ids=company_user_ids,
            type_=NotificationType.new_post,
            title=f"{current_user.name} shared a new post",
            body=(text[:120] if text else "📷 Image"),
            link="/feed",
            related_id=post.id,
            actor_id=current_user.id,
        )

    await session.commit()
    await session.refresh(post)

    serialized = await _serialize_posts(session, [post], current_user.id)
    return serialized[0]


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------
@router.delete("/{post_id}", status_code=status.HTTP_200_OK)
async def delete_post(
    post_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    result = await session.execute(
        select(Post).where(
            Post.id == post_id,
            Post.company_id == company.id,  # ✅
        )
    )
    post = result.scalar_one_or_none()
    if not post:
        raise NotFoundError("Post not found in your company")
    if post.author_id != current_user.id:
        raise ForbiddenError("You can only delete your own posts")

    if post.image_url:
        try:
            fname = post.image_url.rsplit("/", 1)[-1]
            (UPLOAD_DIR / fname).unlink(missing_ok=True)
        except Exception:
            pass

    await session.delete(post)
    await session.commit()
    return {"success": True}


# ---------------------------------------------------------------------------
# LIKE / UNLIKE
# ---------------------------------------------------------------------------
@router.post("/{post_id}/like", response_model=PostRead)
async def toggle_like(
    post_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    result = await session.execute(
        select(Post)
        .options(selectinload(Post.author))
        .where(
            Post.id == post_id,
            Post.company_id == company.id,  # ✅
        )
    )
    post = result.scalar_one_or_none()
    if not post:
        raise NotFoundError("Post not found in your company")

    existing = await session.get(PostLike, (post_id, current_user.id))
    if existing:
        await session.delete(existing)
    else:
        session.add(PostLike(post_id=post_id, user_id=current_user.id))
    await session.commit()

    serialized = await _serialize_posts(session, [post], current_user.id)
    return serialized[0]


# ---------------------------------------------------------------------------
# COMMENTS
# ---------------------------------------------------------------------------
@router.get("/{post_id}/comments", response_model=list[CommentRead])
async def list_comments(
    post_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    # Verify post belongs to company
    post_result = await session.execute(
        select(Post).where(
            Post.id == post_id,
            Post.company_id == company.id,  # ✅
        )
    )
    if not post_result.scalar_one_or_none():
        raise NotFoundError("Post not found in your company")

    result = await session.execute(
        select(PostComment)
        .options(selectinload(PostComment.author))
        .where(
            PostComment.post_id == post_id,
            PostComment.company_id == company.id,  # ✅
        )
        .order_by(PostComment.created_at.asc())
    )
    comments = result.scalars().all()

    return [
        {
            "id": c.id,
            "content": c.content,
            "author": _author_dict(c.author),
            "created_at": c.created_at,
        }
        for c in comments
    ]


@router.post(
    "/{post_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_comment(
    post_id: int,
    payload: CommentCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    post_result = await session.execute(
        select(Post).where(
            Post.id == post_id,
            Post.company_id == company.id,  # ✅
        )
    )
    if not post_result.scalar_one_or_none():
        raise NotFoundError("Post not found in your company")

    comment = PostComment(
        post_id=post_id,
        author_id=current_user.id,
        content=payload.content.strip(),
        company_id=company.id,  # ✅
    )
    session.add(comment)
    await session.commit()
    await session.refresh(comment)

    return {
        "id": comment.id,
        "content": comment.content,
        "author": _author_dict(comment.author),
        "created_at": comment.created_at,
    }


@router.delete(
    "/{post_id}/comments/{comment_id}",
    status_code=status.HTTP_200_OK,
)
async def delete_comment(
    post_id: int,
    comment_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    result = await session.execute(
        select(PostComment).where(
            PostComment.id == comment_id,
            PostComment.post_id == post_id,
            PostComment.company_id == company.id,  # ✅
        )
    )
    comment = result.scalar_one_or_none()
    if not comment:
        raise NotFoundError("Comment not found in your company")
    if comment.author_id != current_user.id:
        raise ForbiddenError("You can only delete your own comments")

    await session.delete(comment)
    await session.commit()
    return {"success": True}