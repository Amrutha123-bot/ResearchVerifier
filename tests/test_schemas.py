import pytest
from uuid import uuid4

from common.schemas import (
    SubmissionCreate,
    ClaimEdit,
    ClaimVerify,
)


class TestSubmissionCreate:
    def test_valid_text_submission(self):
        data = {"input_type": "text", "input_text": "  Valid claim text  "}
        submission = SubmissionCreate(**data)
        assert submission.input_type.value == "text"
        assert submission.input_text == "Valid claim text"

    def test_text_submission_strips_whitespace(self):
        data = {"input_type": "text", "input_text": "\t\n  Claim  \n\t"}
        submission = SubmissionCreate(**data)
        assert submission.input_text == "Claim"

    def test_text_submission_rejects_blank_input_text(self):
        data = {"input_type": "text", "input_text": "   "}
        with pytest.raises(ValueError, match="input_text is required"):
            SubmissionCreate(**data)

    def test_text_submission_rejects_empty_input_text(self):
        data = {"input_type": "text", "input_text": ""}
        with pytest.raises(ValueError, match="input_text is required"):
            SubmissionCreate(**data)

    def test_text_submission_rejects_none_input_text(self):
        data = {"input_type": "text", "input_text": None}
        with pytest.raises(ValueError, match="input_text is required"):
            SubmissionCreate(**data)

    def test_text_submission_rejects_missing_input_text(self):
        data = {"input_type": "text"}
        with pytest.raises(ValueError, match="input_text is required"):
            SubmissionCreate(**data)

    def test_text_submission_enforces_10000_char_limit(self):
        data = {"input_type": "text", "input_text": "x" * 10001}
        with pytest.raises(ValueError, match="exceeds 10000 character limit"):
            SubmissionCreate(**data)

    def test_text_submission_accepts_10000_char_exactly(self):
        data = {"input_type": "text", "input_text": "x" * 10000}
        submission = SubmissionCreate(**data)
        assert len(submission.input_text) == 10000

    def test_text_submission_rejects_document_id(self):
        data = {"input_type": "text", "input_text": "Claim", "document_id": str(uuid4())}
        with pytest.raises(ValueError, match="document_id must not be provided"):
            SubmissionCreate(**data)

    def test_valid_pdf_submission(self):
        doc_id = uuid4()
        data = {"input_type": "pdf", "document_id": str(doc_id)}
        submission = SubmissionCreate(**data)
        assert submission.input_type.value == "pdf"
        assert submission.document_id == doc_id

    def test_pdf_submission_rejects_missing_document_id(self):
        data = {"input_type": "pdf"}
        with pytest.raises(ValueError, match="document_id is required"):
            SubmissionCreate(**data)

    def test_pdf_submission_rejects_input_text(self):
        doc_id = uuid4()
        data = {"input_type": "pdf", "document_id": str(doc_id), "input_text": "Should not be here"}
        with pytest.raises(ValueError, match="input_text must not be provided"):
            SubmissionCreate(**data)

    def test_valid_selected_sources(self):
        data = {"input_type": "text", "input_text": "Claim", "selected_sources": ["document", "web"]}
        submission = SubmissionCreate(**data)
        assert len(submission.selected_sources) == 2

    def test_empty_selected_sources(self):
        data = {"input_type": "text", "input_text": "Claim", "selected_sources": []}
        submission = SubmissionCreate(**data)
        assert submission.selected_sources == []

    def test_none_selected_sources(self):
        data = {"input_type": "text", "input_text": "Claim", "selected_sources": None}
        submission = SubmissionCreate(**data)
        assert submission.selected_sources is None


class TestClaimEdit:
    def test_valid_text_edit(self):
        data = {"text": "  Updated claim text  "}
        edit = ClaimEdit(**data)
        assert edit.text == "Updated claim text"

    def test_valid_status_edit(self):
        data = {"status": "excluded"}
        edit = ClaimEdit(**data)
        assert edit.status == "excluded"

    def test_valid_both_fields(self):
        data = {"text": "Updated", "status": "draft"}
        edit = ClaimEdit(**data)
        assert edit.text == "Updated"
        assert edit.status == "draft"

    def test_rejects_empty_patch(self):
        data = {}
        with pytest.raises(ValueError, match="At least one of text or status must be provided"):
            ClaimEdit(**data)

    def test_rejects_none_both_fields(self):
        data = {"text": None, "status": None}
        with pytest.raises(ValueError, match="At least one of text or status must be provided"):
            ClaimEdit(**data)

    def test_rejects_blank_text(self):
        data = {"text": "   "}
        with pytest.raises(ValueError, match="text must not be blank"):
            ClaimEdit(**data)

    def test_rejects_empty_string_text(self):
        data = {"text": ""}
        with pytest.raises(ValueError, match="text must not be blank"):
            ClaimEdit(**data)

    def test_enforces_10000_char_limit_on_edit(self):
        data = {"text": "x" * 10001}
        with pytest.raises(ValueError, match="exceeds 10000 character limit"):
            ClaimEdit(**data)

    def test_accepts_10000_char_on_edit(self):
        data = {"text": "x" * 10000}
        edit = ClaimEdit(**data)
        assert len(edit.text) == 10000

    def test_rejects_invalid_status(self):
        data = {"status": "invalid_status"}
        with pytest.raises(ValueError):
            ClaimEdit(**data)


class TestClaimVerify:
    def test_valid_single_claim(self):
        data = {"claim_ids": [str(uuid4())]}
        verify = ClaimVerify(**data)
        assert len(verify.claim_ids) == 1

    def test_valid_multiple_claims(self):
        ids = [str(uuid4()) for _ in range(5)]
        data = {"claim_ids": ids}
        verify = ClaimVerify(**data)
        assert len(verify.claim_ids) == 5

    def test_rejects_empty_list(self):
        data = {"claim_ids": []}
        with pytest.raises(ValueError):
            ClaimVerify(**data)

    def test_rejects_more_than_5_claims(self):
        ids = [str(uuid4()) for _ in range(6)]
        data = {"claim_ids": ids}
        with pytest.raises(ValueError):
            ClaimVerify(**data)

    def test_rejects_duplicate_claim_ids(self):
        cid = str(uuid4())
        data = {"claim_ids": [cid, cid]}
        with pytest.raises(ValueError, match="claim_ids must be unique"):
            ClaimVerify(**data)

    def test_rejects_non_uuid_strings(self):
        data = {"claim_ids": ["not-a-uuid"]}
        with pytest.raises(ValueError):
            ClaimVerify(**data)

    def test_rejects_numeric_inputs(self):
        data = {"claim_ids": [123]}
        with pytest.raises(ValueError):
            ClaimVerify(**data)