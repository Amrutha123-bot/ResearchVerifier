
"""Unit tests for the reusable LLM client.

All Groq API calls are mocked. No real API requests are made.
"""

from unittest.mock import MagicMock, patch

import pytest

from common.llm_client import generate


class TestGenerateInputValidation:

    def test_missing_groq_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(RuntimeError, match="GROQ_API_KEY is not set"):
                generate(messages=[{"role": "user", "content": "hello"}])

    def test_unsupported_provider(self):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "anthropic"},
            clear=True,
        ):
            with pytest.raises(RuntimeError, match="Unsupported LLM provider"):
                generate(messages=[{"role": "user", "content": "hello"}])

    def test_default_model_when_groq_model_missing(self):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "sk-test"},
            clear=True,
        ):
            with patch("common.llm_client.groq") as mock_groq:
                mock_client = MagicMock()
                mock_groq.Groq.return_value = mock_client

                mock_response = MagicMock()
                mock_response.choices = [
                    MagicMock(message=MagicMock(content="test response"))
                ]
                mock_client.chat.completions.create.return_value = mock_response

                result = generate(
                    messages=[{"role": "user", "content": "hello"}]
                )

                assert result == "test response"
                mock_client.chat.completions.create.assert_called_once_with(
                    model="openai/gpt-oss-20b",
                    messages=[{"role": "user", "content": "hello"}],
                )


class TestGenerateSuccessful:

    @patch("common.llm_client.groq")
    def test_basic_generation(self, mock_groq):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "sk-test"},
            clear=True,
        ):
            mock_client = MagicMock()
            mock_groq.Groq.return_value = mock_client

            mock_response = MagicMock()
            mock_response.choices = [
                MagicMock(
                    message=MagicMock(content="This is the model response.")
                )
            ]
            mock_client.chat.completions.create.return_value = mock_response

            messages = [{"role": "user", "content": "hello"}]
            result = generate(messages=messages)

            assert result == "This is the model response."
            mock_groq.Groq.assert_called_once_with(api_key="sk-test")
            mock_client.chat.completions.create.assert_called_once_with(
                model="openai/gpt-oss-20b",
                messages=messages,
            )

    @patch("common.llm_client.groq")
    def test_generation_with_kwargs(self, mock_groq):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "sk-test"},
            clear=True,
        ):
            mock_client = MagicMock()
            mock_groq.Groq.return_value = mock_client

            mock_response = MagicMock()
            mock_response.choices = [
                MagicMock(message=MagicMock(content="response with kwargs"))
            ]
            mock_client.chat.completions.create.return_value = mock_response

            messages = [{"role": "user", "content": "test"}]
            result = generate(
                messages=messages,
                temperature=0.7,
                max_tokens=100,
            )

            assert result == "response with kwargs"
            mock_client.chat.completions.create.assert_called_once_with(
                model="openai/gpt-oss-20b",
                messages=messages,
                temperature=0.7,
                max_tokens=100,
            )


class TestGenerateEmptyResponse:

    @patch("common.llm_client.groq")
    def test_empty_choices_raises(self, mock_groq):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "sk-test"},
            clear=True,
        ):
            mock_client = MagicMock()
            mock_groq.Groq.return_value = mock_client

            mock_response = MagicMock()
            mock_response.choices = []
            mock_client.chat.completions.create.return_value = mock_response

            with pytest.raises(RuntimeError, match="no choices"):
                generate(messages=[{"role": "user", "content": "hello"}])

    @patch("common.llm_client.groq")
    def test_empty_message_content_raises(self, mock_groq):
        with patch.dict(
            "os.environ",
            {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "sk-test"},
            clear=True,
        ):
            mock_client = MagicMock()
            mock_groq.Groq.return_value = mock_client

            mock_response = MagicMock()
            mock_response.choices = [
                MagicMock(message=MagicMock(content=None))
            ]
            mock_client.chat.completions.create.return_value = mock_response

            with pytest.raises(RuntimeError, match="empty message content"):
                generate(messages=[{"role": "user", "content": "hello"}])
