import hashlib
import io

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.ai.rag_service import (
    RAGUnavailableError,
    answer_question,
    delete_document_vectors,
    index_document,
)
from app.ai.workspace_assistant import answer_workspace_question
from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.core.config import settings
from app.exceptions import ForbiddenError, NotFoundError
from app.models.ai_document import AIDocument
from app.models.user import UserRole
from app.schemas.ai_assistant import (
    AIChatRequest,
    AIChatResponse,
    AIDocumentRead,
)

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

MAX_PDF_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 500
MAX_EXTRACTED_CHARACTERS = 3_000_000
DOCUMENT_ADMIN_ROLES = {
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.admin,
    UserRole.hr_admin,
    UserRole.hr,
}


def _require_enabled() -> None:
    if not settings.ENABLE_RAG_ASSISTANT:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI policy assistant is disabled.",
        )


def _require_document_admin(user: CurrentUser) -> None:
    if user.role not in DOCUMENT_ADMIN_ROLES:
        raise ForbiddenError("Only HR administrators can manage policy documents")


def _safe_file_name(name: str | None) -> str:
    normalized = (name or "policy.pdf").replace("\\", "/").rsplit("/", 1)[-1]
    normalized = "".join(
        character for character in normalized
        if character.isprintable() and character not in '<>:"|?*'
    ).strip()
    return (normalized or "policy.pdf")[:255]


def _extract_pages(content: bytes) -> list[tuple[int, str]]:
    try:
        reader = PdfReader(io.BytesIO(content), strict=False)
    except (PdfReadError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="The uploaded PDF is invalid.") from exc

    if reader.is_encrypted:
        raise HTTPException(status_code=422, detail="Encrypted PDFs are not supported.")
    if not reader.pages:
        raise HTTPException(status_code=422, detail="The PDF contains no pages.")
    if len(reader.pages) > MAX_PDF_PAGES:
        raise HTTPException(
            status_code=413,
            detail=f"PDFs may contain at most {MAX_PDF_PAGES} pages.",
        )

    pages = []
    extracted_characters = 0
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except (PdfReadError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Could not read page {page_number} of the PDF.",
            ) from exc
        extracted_characters += len(text)
        if extracted_characters > MAX_EXTRACTED_CHARACTERS:
            raise HTTPException(
                status_code=413,
                detail="The PDF contains too much text to index.",
            )
        if text.strip():
            pages.append((page_number, text))

    if not pages:
        raise HTTPException(
            status_code=422,
            detail="The PDF has no extractable text. Scanned PDFs require OCR.",
        )
    return pages


@router.post("/chat", response_model=AIChatResponse)
async def chat_with_policy_assistant(
    payload: AIChatRequest,
    current_user: CurrentUser,
    company: CurrentCompany,
    session: DbSession,
):
    if payload.mode == "workspace":
        return await answer_workspace_question(
            payload.question, session, current_user, company.id
        )
    _require_enabled()
    try:
        result = await answer_question(payload.question, company.id)
    except RAGUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return result


@router.get("/documents", response_model=list[AIDocumentRead])
async def list_policy_documents(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    _require_enabled()
    _require_document_admin(current_user)
    result = await session.execute(
        select(AIDocument)
        .where(AIDocument.company_id == company.id)
        .order_by(AIDocument.created_at.desc())
        .limit(200)
    )
    return list(result.scalars().all())


@router.post(
    "/documents",
    response_model=AIDocumentRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_policy_document(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
    file: UploadFile = File(...),
):
    _require_enabled()
    _require_document_admin(current_user)

    file_name = _safe_file_name(file.filename)
    if not file_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    content = await file.read(MAX_PDF_BYTES + 1)
    if len(content) > MAX_PDF_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"PDFs may not exceed {MAX_PDF_BYTES // (1024 * 1024)} MB.",
        )
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
    if not content.lstrip().startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="The uploaded file is not a PDF.")

    pages = _extract_pages(content)
    digest = hashlib.sha256(content).hexdigest()
    existing_result = await session.execute(
        select(AIDocument).where(
            AIDocument.company_id == company.id,
            AIDocument.sha256 == digest,
        )
    )
    document = existing_result.scalar_one_or_none()
    if document and document.status == "indexed":
        return document
    if document and document.status == "processing":
        raise HTTPException(
            status_code=409,
            detail="This policy document is already being indexed.",
        )

    if document:
        document.file_name = file_name
        document.status = "processing"
        document.chunk_count = 0
        document.error_message = None
    else:
        document = AIDocument(
            company_id=company.id,
            file_name=file_name,
            sha256=digest,
            status="processing",
            uploaded_by_id=current_user.id,
        )
        session.add(document)

    try:
        await session.commit()
        await session.refresh(document)
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, "args", None) and exc.orig.args[0] == 1062:
            raise HTTPException(
                status_code=409,
                detail="This policy document is already being indexed.",
            ) from exc
        raise

    try:
        chunk_count = await index_document(
            document_id=document.id,
            company_id=company.id,
            file_name=file_name,
            pages=pages,
        )
    except RAGUnavailableError as exc:
        document.status = "failed"
        document.error_message = str(exc)[:500]
        await session.commit()
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    document.status = "indexed"
    document.chunk_count = chunk_count
    document.error_message = None
    await session.commit()
    await session.refresh(document)
    return document


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy_document(
    document_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    _require_enabled()
    _require_document_admin(current_user)

    result = await session.execute(
        select(AIDocument).where(
            AIDocument.id == document_id,
            AIDocument.company_id == company.id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise NotFoundError("Policy document not found")
    if document.status == "processing":
        raise HTTPException(
            status_code=409,
            detail="Wait for indexing to finish before deleting this document.",
        )

    try:
        await delete_document_vectors(document.id, company.id)
    except RAGUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    await session.delete(document)
    await session.commit()
