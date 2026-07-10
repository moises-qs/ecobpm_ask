import json
from datetime import datetime, timezone
from pathlib import Path

from ecobpm_chatbot.core.models import ChatAnswer

DEFAULT_LOG_PATH = Path("logs/conversations.jsonl")


class ConversationLogger:
    """Registra cada pregunta/respuesta en un archivo JSON Lines para auditoría y depuración."""

    def __init__(self, log_path: Path = DEFAULT_LOG_PATH):
        self._log_path = log_path

    def log(self, question: str, answer: ChatAnswer, cached: bool) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "question": question,
            "sql": answer.sql,
            "row_count": answer.row_count,
            "no_sql": answer.no_sql,
            "no_data": answer.no_data,
            "natural_response": answer.natural_response,
            "sql_error": answer.sql_error,
            "cached": cached,
        }
        with self._log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
