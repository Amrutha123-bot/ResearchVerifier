"""Idempotent PDF indexing into PostgreSQL and Qdrant."""

import hashlib
import uuid
from pathlib import Path
from common.document_leases import renew_document_lease
from services.ingest_worker.errors import LeaseLostError
from qdrant_client.http.models import Distance, PointStruct, VectorParams

from common.embeddings import EMBEDDING_DIM, embed_texts
from common.models import Chunk, Document
from common.qdrant_client import get_qdrant
from services.ingest_worker.pdf_parser import extract_pdf_pages
from common.chunking import chunk_pages


COLLECTION_NAME = "documents"
DOCUMENT_NAMESPACE = uuid.NAMESPACE_URL

def _ensure_lease(
    db,
    document_id: uuid.UUID,
    owner_token: str,
) -> None:
    """Renew the lease or stop processing if ownership was lost."""

    if not renew_document_lease(db, document_id, owner_token):
        raise LeaseLostError(
            f"Lost processing lease for document {document_id}."
        )

def _document_id(pdf_path: Path) -> uuid.UUID:
    """Generate a stable document ID from the PDF contents."""
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    return uuid.uuid5(DOCUMENT_NAMESPACE, f"research-verifier:{digest}")


def _ensure_collection(client) -> None:
    """Create the vector collection if it does not exist."""
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=EMBEDDING_DIM,
                distance=Distance.COSINE,
            ),
        )


def index_pdf(
    pdf_path: str | Path,
    db,
    document_id: uuid.UUID | None = None,
    *,
    owner_token: str,
) -> dict:
    """Extract, embed and index a PDF in PostgreSQL and Qdrant."""

    path = Path(pdf_path)

    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")

    document_id = document_id or _document_id(path)
    _ensure_lease(db, document_id, owner_token)

    pages = extract_pdf_pages(path)
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError("No text chunks were generated from this PDF.")

    vectors = embed_texts([chunk["text"] for chunk in chunks])

    if len(vectors) != len(chunks):
        raise RuntimeError("Chunk and embedding counts do not match.")

    _ensure_lease(db, document_id, owner_token)

    document = db.get(Document, document_id)

    if document is None:
        raise ValueError(
            f"Document {document_id} disappeared during indexing."
        )

    document.filename = path.name
    document.mime_type = "application/pdf"
    document.pages = len(pages)

    # Stable chunk IDs make retries safe.
    db.query(Chunk).filter(
        Chunk.document_id == document_id
    ).delete(synchronize_session=False)

    chunk_rows = []
    points = []

    for chunk, vector in zip(chunks, vectors):
        chunk_id = uuid.uuid5(
            document_id,
            f"page:{chunk['page']}:chunk:{chunk['chunk_index']}",
        )

        chunk_rows.append(
            Chunk(
                id=chunk_id,
                document_id=document_id,
                page=chunk["page"],
                chunk_index=chunk["chunk_index"],
                text=chunk["text"],
                embedding_id=str(chunk_id),
            )
        )

        points.append(
            PointStruct(
                id=str(chunk_id),
                vector=vector,
                payload={
                    "document_id": str(document_id),
                    "page": chunk["page"],
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                },
            )
        )
    _ensure_lease(db, document_id, owner_token)
    db.add_all(chunk_rows)
    db.commit()
    _ensure_lease(db, document_id, owner_token)

    client = get_qdrant()

    try:
        _ensure_collection(client)
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True,
        )

        _ensure_lease(db, document_id, owner_token)

    except Exception:
        db.rollback()
        raise

    finally:
        client.close()

    return {
        "document_id": str(document_id),
        "filename": path.name,
        "pages": len(pages),
        "chunks": len(chunks),
        "vectors": len(points),
        "embedding_dimensions": EMBEDDING_DIM,
    }
