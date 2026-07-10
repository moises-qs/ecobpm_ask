import re

from ecobpm_chatbot.core.models import ChatAnswer


def _normalize(question: str) -> str:
    return re.sub(r"\s+", " ", question.strip().lower())


class QuestionCache:
    """Cache en memoria: evita repetir la llamada a Gemini/SQL Server para una pregunta
    ya respondida en la misma sesión."""

    def __init__(self):
        self._store: dict[str, ChatAnswer] = {}

    def get(self, question: str) -> ChatAnswer | None:
        return self._store.get(_normalize(question))

    def set(self, question: str, answer: ChatAnswer) -> None:
        self._store[_normalize(question)] = answer
