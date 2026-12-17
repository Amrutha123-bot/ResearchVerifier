
from unittest.mock import MagicMock, patch

import pytest
from pdfminer.pdfdocument import PDFEncryptionError

from services.ingest_worker.pdf_parser import (
    extract_pdf_pages,
    PDFExtractionError,
    MissingPDFError,
    EncryptedPDFError,
    EmptyPDFError,
)


@pytest.fixture
def pdf_path(tmp_path):
    path = tmp_path / "sample.pdf"
    path.touch()
    return path


def mock_pdf(texts):
    pdf = MagicMock()
    pdf.doc.encryption = None
    pdf.pages = []

    for text in texts:
        page = MagicMock()
        page.extract_text.return_value = text
        pdf.pages.append(page)

    return pdf


def test_single_page(pdf_path):
    pdf = mock_pdf(["Research Verifier"])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        assert extract_pdf_pages(pdf_path) == [
            {
                "page": 1,
                "text": "Research Verifier",
                "has_text": True,
            }
        ]


def test_multiple_pages(pdf_path):
    pdf = mock_pdf(["First", "Second", "Third"])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        result = extract_pdf_pages(pdf_path)

        assert len(result) == 3
        assert [p["page"] for p in result] == [1, 2, 3]
        assert [p["text"] for p in result] == [
            "First", "Second", "Third"
        ]


@pytest.mark.parametrize("blank", [None, "", "   \n"])
def test_blank_page_preserved(pdf_path, blank):
    pdf = mock_pdf(["First", blank, "Third"])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        result = extract_pdf_pages(pdf_path)

        assert result[1] == {
            "page": 2,
            "text": None,
            "has_text": False,
        }
        assert result[2]["page"] == 3


def test_short_text_preserved(pdf_path):
    pdf = mock_pdf(["A"])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        result = extract_pdf_pages(pdf_path)

        assert result[0]["text"] == "A"
        assert result[0]["has_text"] is True


def test_missing_file(tmp_path):
    with pytest.raises(MissingPDFError):
        extract_pdf_pages(tmp_path / "missing.pdf")


def test_directory_rejected(tmp_path):
    with pytest.raises(MissingPDFError):
        extract_pdf_pages(tmp_path)


def test_corrupt_pdf(tmp_path):
    path = tmp_path / "corrupt.pdf"
    path.write_bytes(b"This is not a PDF")

    with pytest.raises(PDFExtractionError):
        extract_pdf_pages(path)


def test_no_pages(pdf_path):
    pdf = mock_pdf([])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        with pytest.raises(EmptyPDFError):
            extract_pdf_pages(pdf_path)


def test_no_extractable_text(pdf_path):
    pdf = mock_pdf([None, "", "   "])

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        with pytest.raises(EmptyPDFError, match="OCR"):
            extract_pdf_pages(pdf_path)


def test_encrypted_pdf(pdf_path):
    pdf = mock_pdf(["Some text"])
    pdf.doc.encryption = ("encrypted", {})

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        with pytest.raises(EncryptedPDFError):
            extract_pdf_pages(pdf_path)


def test_password_protected_pdf(pdf_path):
    with patch(
        "pdfplumber.open",
        side_effect=PDFEncryptionError("Password required"),
    ):
        with pytest.raises(EncryptedPDFError):
            extract_pdf_pages(pdf_path)


def test_page_extraction_failure(pdf_path):
    pdf = mock_pdf(["First", "Second"])
    pdf.pages[1].extract_text.side_effect = RuntimeError(
        "Extraction failed"
    )

    with patch("pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value = pdf

        with pytest.raises(PDFExtractionError, match="page 2"):
            extract_pdf_pages(pdf_path)


def test_pdf_resources_closed(pdf_path):
    pdf = mock_pdf(["Research"])

    with patch("pdfplumber.open") as opened:
        context = opened.return_value
        context.__enter__.return_value = pdf

        extract_pdf_pages(pdf_path)

        context.__exit__.assert_called_once()



def test_wrapped_encryption_error(pdf_path):
    from pdfplumber.pdf import PdfminerException

    error = PdfminerException(
        PDFEncryptionError("Password required")
    )

    with patch("pdfplumber.open", side_effect=error):
        with pytest.raises(EncryptedPDFError):
            extract_pdf_pages(pdf_path)


def test_wrapped_non_encryption_error(pdf_path):
    from pdfplumber.pdf import PdfminerException

    error = PdfminerException(
        ValueError("Invalid PDF")
    )

    with patch("pdfplumber.open", side_effect=error):
        with pytest.raises(PDFExtractionError) as exc:
            extract_pdf_pages(pdf_path)

        assert type(exc.value) is PDFExtractionError
