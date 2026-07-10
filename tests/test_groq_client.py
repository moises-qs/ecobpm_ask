from unittest.mock import MagicMock, patch

import httpx
import pytest
from groq import RateLimitError

from ecobpm_chatbot.llm.groq_client import _complete_with_retry


def _make_rate_limit_error(retry_after: str | None) -> RateLimitError:
    headers = {"retry-after": retry_after} if retry_after else {}
    response = httpx.Response(
        status_code=429,
        headers=headers,
        request=httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions"),
    )
    return RateLimitError("429 rate limit exceeded", response=response, body=None)


def _make_success_result(content: str):
    choice = MagicMock()
    choice.message.content = content
    result = MagicMock()
    result.choices = [choice]
    return result


@patch("ecobpm_chatbot.llm.groq_client.time.sleep")
def test_complete_with_retry_retries_after_rate_limit(mock_sleep):
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        _make_rate_limit_error(retry_after="3"),
        _make_success_result("respuesta-ok"),
    ]

    result = _complete_with_retry(client, "modelo-x", "system", "prompt")

    assert result == "respuesta-ok"
    assert client.chat.completions.create.call_count == 2
    mock_sleep.assert_called_once_with(4.0)


@patch("ecobpm_chatbot.llm.groq_client.time.sleep")
def test_complete_with_retry_uses_default_delay_without_header(mock_sleep):
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        _make_rate_limit_error(retry_after=None),
        _make_success_result("respuesta-ok"),
    ]

    result = _complete_with_retry(client, "modelo-x", "system", "prompt")

    assert result == "respuesta-ok"
    mock_sleep.assert_called_once_with(20.0)


@patch("ecobpm_chatbot.llm.groq_client.time.sleep")
def test_complete_with_retry_raises_after_max_attempts(mock_sleep):
    client = MagicMock()
    client.chat.completions.create.side_effect = _make_rate_limit_error(retry_after="1")

    with pytest.raises(RateLimitError):
        _complete_with_retry(client, "modelo-x", "system", "prompt")

    assert client.chat.completions.create.call_count == 3
    assert mock_sleep.call_count == 2
