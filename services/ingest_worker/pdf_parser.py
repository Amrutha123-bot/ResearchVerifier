from services.ingest_worker.errors import PermanentIngestionError
"""Page-level PDF text extraction for Research Verifier."""

from pathlib import Path

import pdfplumber
from pdfminer.pdfdocument import PDFEncryptionError
from pdfplumber.pdf import PdfminerException


class PDFExtractionError(PermanentIngestionError):
    """Raised when PDF extraction fails permanently."""


class MissingPDFError(PDFExtractionError):
    """Raised when the supplied path is not a file."""


class EncryptedPDFError(PDFExtractionError):
    """Raised when a PDF is encrypted."""


class EmptyPDFError(PDFExtractionError):
    """Raised when a PDF contains no extractable text."""


def extract_pdf_pages(pdf_path: str | Path) -> list[dict]:
    """Extract PDF text while preserving one-based page numbers."""

    path = Path(pdf_path)

    if not path.is_file():
        raise MissingPDFError(
            f"PDF file does not exist or is not a file: {path}"
        )

    results = []

    try:
        with pdfplumber.open(path) as pdf:

            if pdf.doc.encryption is not None:
                raise EncryptedPDFError(
                    "Encrypted PDFs are not supported."
                )

            if not pdf.pages:
                raise EmptyPDFError("PDF contains no pages.")

            for page_number, page in enumerate(
                pdf.pages, start=1
            ):
                try:
                    text = page.extract_text()
                except Exception as exc:
                    raise PDFExtractionError(
                        f"Text extraction failed on page "
                        f"{page_number}: {exc}"
                    ) from exc

                has_text = bool(text and text.strip())

                results.append({
                    "page": page_number,
                    "text": text if has_text else None,
                    "has_text": has_text,
                })

    except PDFExtractionError:
        raise

    except PDFEncryptionError as exc:
        raise EncryptedPDFError(
            "Encrypted or password-protected PDF."
        ) from exc

    except PdfminerException as exc:
        original_error = exc.args[0] if exc.args else None

        if isinstance(original_error, PDFEncryptionError):
            raise EncryptedPDFError(
                "Encrypted or password-protected PDF."
            ) from exc

        raise PDFExtractionError(
            f"Unable to read PDF: {path.name}: {exc}"
        ) from exc


    except Exception as exc:
        raise PDFExtractionError(
            f"Unable to read PDF: {path.name}: {exc}"
        ) from exc

    if not any(record["has_text"] for record in results):
        raise EmptyPDFError(
            "PDF contains no extractable text. "
            "OCR is outside the current project scope."
        )

    return results
