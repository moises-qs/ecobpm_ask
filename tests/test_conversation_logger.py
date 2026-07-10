import json

from ecobpm_chatbot.core.conversation_logger import ConversationLogger
from ecobpm_chatbot.core.models import ChatAnswer


def test_log_writes_one_json_line_with_expected_fields(tmp_path):
    log_path = tmp_path / "logs" / "conversations.jsonl"
    logger = ConversationLogger(log_path=log_path)
    answer = ChatAnswer(
        sql="SELECT TOP 10 * FROM Dim_Site;",
        natural_response="Hay 39 sites registrados.",
        row_count=39,
    )

    logger.log("¿Cuántos sites hay?", answer, cached=False)

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    assert entry["question"] == "¿Cuántos sites hay?"
    assert entry["sql"] == "SELECT TOP 10 * FROM Dim_Site;"
    assert entry["natural_response"] == "Hay 39 sites registrados."
    assert entry["row_count"] == 39
    assert entry["cached"] is False
    assert entry["no_sql"] is False
    assert entry["no_data"] is False
    assert "timestamp" in entry


def test_log_appends_multiple_entries(tmp_path):
    log_path = tmp_path / "conversations.jsonl"
    logger = ConversationLogger(log_path=log_path)
    answer = ChatAnswer(sql=None, natural_response=None, no_sql=True)

    logger.log("pregunta 1", answer, cached=False)
    logger.log("pregunta 2", answer, cached=True)

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[1])["cached"] is True
