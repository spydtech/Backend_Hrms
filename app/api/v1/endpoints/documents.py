# import os
# import uuid
# from pathlib import Path

# from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.document import Document
# from app.models.user import UserRole
# from app.schemas.document import DocumentRead

# router = APIRouter(prefix="/aadhar", tags=["documents"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

# UPLOAD_DIR = Path("uploads/documents")
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# MAX_FILE_SIZE_MB = 10


# def _serialize(doc: Document) -> dict:
#     return {
#         "id": doc.id,
#         "employee_id": doc.employee_id,
#         "employeeId": doc.employee_id,
#         "id_type": doc.id_type,
#         "idType": doc.id_type,
#         "id_number": doc.id_number,
#         "idNumber": doc.id_number,
#         "file_path": doc.file_path,
#         "fileName": doc.file_name,
#         "image": doc.file_name,
#         "uploaded_at": doc.uploaded_at,
#     }


# @router.get("/get/{employee_id}", response_model=list[DocumentRead])
# async def get_documents(employee_id: str, session: DbSession, current_user: CurrentUser):
#     # self or HR
#     if employee_id != current_user.employee_id and current_user.role not in HR_ROLES:
#         raise ForbiddenError("Not enough permissions")

#     result = await session.execute(
#         select(Document).where(Document.employee_id == employee_id).order_by(Document.id)
#     )
#     return [_serialize(d) for d in result.scalars().all()]


# @router.post("/save", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
# async def save_document(
#     session: DbSession,
#     current_user: CurrentUser,
#     idType: str = Form(...),
#     idNumber: str = Form(...),
#     employeeId: str = Form(...),
#     file: UploadFile | None = File(None),
# ):
#     if employeeId != current_user.employee_id and current_user.role not in HR_ROLES:
#         raise ForbiddenError("Not enough permissions")

#     file_path = None
#     file_name = None
#     if file is not None:
#         content = await file.read()
#         if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
#             raise HTTPException(413, f"File exceeds {MAX_FILE_SIZE_MB}MB limit")
#         ext = Path(file.filename).suffix
#         unique = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_DIR / unique
#         dest.write_bytes(content)
#         file_path = f"/uploads/documents/{unique}"
#         file_name = file.filename

#     doc = Document(
#         user_id=current_user.id,
#         employee_id=employeeId,
#         id_type=idType,
#         id_number=idNumber,
#         file_path=file_path,
#         file_name=file_name,
#     )
#     session.add(doc)
#     await session.commit()
#     await session.refresh(doc)
#     return _serialize(doc)


# @router.put("/update", response_model=DocumentRead)
# async def update_document(
#     session: DbSession,
#     current_user: CurrentUser,
#     idType: str = Form(...),
#     idNumber: str = Form(...),
#     employeeId: str = Form(...),
#     file: UploadFile | None = File(None),
# ):
#     if employeeId != current_user.employee_id and current_user.role not in HR_ROLES:
#         raise ForbiddenError("Not enough permissions")

#     result = await session.execute(
#         select(Document).where(
#             Document.employee_id == employeeId, Document.id_type == idType
#         )
#     )
#     doc = result.scalar_one_or_none()
#     if not doc:
#         raise NotFoundError("Document not found")

#     doc.id_number = idNumber
#     if file is not None:
#         content = await file.read()
#         if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
#             raise HTTPException(413, f"File exceeds {MAX_FILE_SIZE_MB}MB limit")
#         ext = Path(file.filename).suffix
#         unique = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_DIR / unique
#         dest.write_bytes(content)
#         doc.file_path = f"/uploads/documents/{unique}"
#         doc.file_name = file.filename

#     await session.commit()
#     await session.refresh(doc)
#     return _serialize(doc)


# @router.delete("/{employee_id}/{id_type}")
# async def delete_document(
#     employee_id: str,
#     id_type: str,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if employee_id != current_user.employee_id and current_user.role not in HR_ROLES:
#         raise ForbiddenError("Not enough permissions")

#     result = await session.execute(
#         select(Document).where(
#             Document.employee_id == employee_id, Document.id_type == id_type
#         )
#     )
#     rows = list(result.scalars().all())
#     if not rows:
#         raise NotFoundError("Document not found")

#     for row in rows:
#         if row.file_path:
#             disk = Path(row.file_path.lstrip("/"))
#             if disk.exists():
#                 try:
#                     disk.unlink()
#                 except OSError:
#                     pass
#         await session.delete(row)

#     await session.commit()
#     return {"success": True, "message": "Document deleted"}



import os
import uuid
import hashlib
import hmac
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import delete, func, select

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Added
from app.core.config import settings
from app.exceptions import ForbiddenError, NotFoundError
from app.models.document import Document, DocumentReview
from app.models.user import User, UserRole
from app.schemas.document import DocumentRead

router = APIRouter(prefix="/aadhar", tags=["documents"])

HR_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.hr_admin,
    UserRole.hr,
    UserRole.admin,
)

UPLOAD_DIR = Path("uploads/documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE_MB = 10


def _serialize(doc: Document, review: DocumentReview | None = None) -> dict:
    return {
        "id": doc.id,
        "employee_id": doc.employee_id,
        "employeeId": doc.employee_id,
        "id_type": doc.id_type,
        "idType": doc.id_type,
        "id_number": doc.id_number,
        "idNumber": doc.id_number,
        "file_path": doc.file_path,
        "fileName": doc.file_name,
        "image": doc.file_name,
        "uploaded_at": doc.uploaded_at,
        "review_status": review.status if review else "pending",
        "review_comment": review.comment if review else None,
        "reviewed_at": review.reviewed_at if review else None,
        "reviewed_by": review.reviewed_by if review else None,
    }


async def _get_target_user(
    session, employee_id: str, current_user: CurrentUser, company_id: int
) -> User:
    """
    Resolve an employee and ensure they belong to the active company.
    - Employees can only access their own records.
    - HR can access anyone in their company.
    """
    if employee_id == current_user.employee_id:
        return current_user

    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Not enough permissions")

    result = await session.execute(
        select(User).where(
            User.employee_id == employee_id,
            User.company_id == company_id,  # ✅ Must match active company
        )
    )
    target = result.scalar_one_or_none()
    if not target:
        raise NotFoundError(f"Employee {employee_id} not found in your company")
    return target


@router.get("/get/{employee_id}", response_model=list[DocumentRead])
async def get_documents(
    employee_id: str,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    target_user = await _get_target_user(
        session, employee_id, current_user, company.id
    )

    result = await session.execute(
        select(Document, DocumentReview)
        .outerjoin(DocumentReview, DocumentReview.document_id == Document.id)
        .where(Document.user_id == target_user.id)  # ✅ Using user_id for safety
        .order_by(Document.id)
    )
    return [_serialize(doc, review) for doc, review in result.all()]


class ReviewRequest(BaseModel):
    status: Literal["verified", "rejected"]
    comment: str | None = Field(default=None, max_length=500)
    version: str = Field(min_length=64, max_length=64)

    @model_validator(mode="after")
    def validate_comment(self):
        self.comment = self.comment.strip() if self.comment else None
        if self.status == "rejected" and not self.comment:
            raise ValueError("A reason is required when rejecting a document.")
        return self


def _require_reviewer(current_user):
    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Only HR or an administrator can review documents")


def _review_version(doc):
    value = f"{doc.id}\0{doc.id_number or ''}\0{doc.file_path or ''}"
    return hmac.new(settings.SECRET_KEY.encode(), value.encode(), hashlib.sha256).hexdigest()


@router.get("/reviews")
async def list_document_reviews(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
    status_filter: Literal["pending", "verified", "rejected"] | None = Query(None, alias="status"),
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
):
    _require_reviewer(current_user)
    conditions = [User.company_id == company.id, Document.file_path.is_not(None), Document.user_id != current_user.id]
    if status_filter == "pending":
        conditions.append(DocumentReview.document_id.is_(None))
    elif status_filter:
        conditions.append(DocumentReview.status == status_filter)
    query = select(Document, User.name, DocumentReview).join(User, User.id == Document.user_id).outerjoin(
        DocumentReview, DocumentReview.document_id == Document.id
    ).where(*conditions)
    total = await session.scalar(select(func.count()).select_from(query.subquery()))
    rows = (await session.execute(
        query.order_by(Document.uploaded_at.desc(), Document.id.desc()).offset((page - 1) * size).limit(size)
    )).all()
    return {"data": [{**_serialize(doc, review), "employee_name": name, "version": _review_version(doc)} for doc, name, review in rows], "total": total}


async def _reviewable_document(session, current_user, company_id, document_id, lock=False):
    _require_reviewer(current_user)
    query = select(Document).join(User, User.id == Document.user_id).where(
        Document.id == document_id, User.company_id == company_id, Document.user_id != current_user.id
    )
    if lock:
        query = query.with_for_update()
    doc = (await session.execute(query)).scalar_one_or_none()
    if not doc or not doc.file_path:
        raise NotFoundError("Uploaded document not found")
    return doc


@router.get("/reviews/{document_id}/file")
async def download_review_document(document_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    doc = await _reviewable_document(session, current_user, company.id, document_id)
    path = (UPLOAD_DIR / Path(doc.file_path).name).resolve()
    if path.parent != UPLOAD_DIR.resolve() or not path.is_file():
        raise NotFoundError("Document file not found")
    return FileResponse(path, filename=doc.file_name or path.name, media_type="application/octet-stream")


@router.put("/reviews/{document_id}", response_model=DocumentRead)
async def review_document(document_id: int, payload: ReviewRequest, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    doc = await _reviewable_document(session, current_user, company.id, document_id, lock=True)
    if not hmac.compare_digest(payload.version, _review_version(doc)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Document changed. Reload and review the current version.")
    review = await session.get(DocumentReview, document_id)
    if review is None:
        review = DocumentReview(document_id=document_id)
        session.add(review)
    review.status = payload.status
    review.comment = payload.comment
    review.reviewed_by = current_user.id
    review.reviewed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    await session.commit()
    await session.refresh(review)
    return _serialize(doc, review)


@router.post("/save", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def save_document(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    idType: str = Form(...),
    idNumber: str = Form(...),
    employeeId: str = Form(...),
    file: UploadFile | None = File(None),
):
    target_user = await _get_target_user(
        session, employeeId, current_user, company.id
    )

    file_path = None
    file_name = None
    if file is not None:
        content = await file.read()
        if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise HTTPException(413, f"File exceeds {MAX_FILE_SIZE_MB}MB limit")
        ext = Path(file.filename).suffix
        unique = f"{uuid.uuid4().hex}{ext}"
        dest = UPLOAD_DIR / unique
        dest.write_bytes(content)
        file_path = f"/uploads/documents/{unique}"
        file_name = file.filename

    doc = Document(
        user_id=target_user.id,  # ✅ Attach to the correct employee
        employee_id=employeeId,
        id_type=idType,
        id_number=idNumber,
        file_path=file_path,
        file_name=file_name,
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)
    return _serialize(doc)


@router.put("/update", response_model=DocumentRead)
async def update_document(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    idType: str = Form(...),
    idNumber: str = Form(...),
    employeeId: str = Form(...),
    file: UploadFile | None = File(None),
):
    target_user = await _get_target_user(
        session, employeeId, current_user, company.id
    )

    result = await session.execute(
        select(Document).where(
            Document.user_id == target_user.id,  # ✅
            Document.id_type == idType,
        ).with_for_update()
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundError("Document not found")

    changed = doc.id_number != idNumber or file is not None
    doc.id_number = idNumber
    if file is not None:
        content = await file.read()
        if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise HTTPException(413, f"File exceeds {MAX_FILE_SIZE_MB}MB limit")
        ext = Path(file.filename).suffix
        unique = f"{uuid.uuid4().hex}{ext}"
        dest = UPLOAD_DIR / unique
        dest.write_bytes(content)
        doc.file_path = f"/uploads/documents/{unique}"
        doc.file_name = file.filename

    if changed:
        await session.execute(delete(DocumentReview).where(DocumentReview.document_id == doc.id))
    await session.commit()
    await session.refresh(doc)
    return _serialize(doc)


@router.delete("/{employee_id}/{id_type}")
async def delete_document(
    employee_id: str,
    id_type: str,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    target_user = await _get_target_user(
        session, employee_id, current_user, company.id
    )

    result = await session.execute(
        select(Document).where(
            Document.user_id == target_user.id,  # ✅
            Document.id_type == id_type,
        )
    )
    rows = list(result.scalars().all())
    if not rows:
        raise NotFoundError("Document not found")

    for row in rows:
        if row.file_path:
            disk = Path(row.file_path.lstrip("/"))
            if disk.exists():
                try:
                    disk.unlink()
                except OSError:
                    pass
        await session.delete(row)

    await session.commit()
    return {"success": True, "message": "Document deleted"}