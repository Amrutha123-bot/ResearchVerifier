from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from common.config import ROOT_DIR
from common.database import get_db
from common.models import Document, OutboxEvent


router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = ROOT_DIR / "data" / "uploads"
MAX_FILE_SIZE = 25 * 1024 * 1024


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Save a PDF and queue it for background ingestion."""

    filename = Path(file.filename or "document.pdf").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    document_id = uuid4()
    destination = UPLOAD_DIR / f"{document_id}.pdf"
    size = 0
    first_chunk = True
    document_saved = False

    try:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                if first_chunk:
                    if not chunk.startswith(b"%PDF-"):
                        raise HTTPException(
                            status_code=400,
                            detail="The uploaded file is not a valid PDF.",
                        )
                    first_chunk = False

                size += len(chunk)

                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="PDF exceeds the 25 MB limit.",
                    )

                output.write(chunk)

        if first_chunk:
            raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")

        document = Document(
            id=document_id,
            filename=filename,
            mime_type="application/pdf",
            status="queued",
        )
        db.add(document)
        db.flush()

        event = OutboxEvent(
            event_type="document.ingestion.requested",
            aggregate_id=document_id,
            payload={
                "document_id": str(document_id),
                "file_path": str(destination),
            },
        )
        db.add(event)
        db.commit()
        document_saved = True

        return {
            "document_id": str(document_id),
            "filename": filename,
            "size_bytes": size,
            "status": "queued",
            "message": "PDF uploaded and ingestion event saved.",
        }

    except HTTPException:
        if not document_saved and destination.exists():
            destination.unlink()
        raise

    except Exception:
        db.rollback()
        if not document_saved and destination.exists():
            destination.unlink()
        raise HTTPException(
            status_code=500,
            detail="Failed to upload document.",
        )

    finally:
        await file.close()
