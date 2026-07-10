from unittest.mock import MagicMock

from ecobpm_chatbot.query.executor import execute_query, format_result_as_text


def _fake_connection_factory(rows, columns):
    cursor = MagicMock()
    cursor.description = [(col,) for col in columns] if columns else None
    cursor.fetchall.return_value = rows

    conn = MagicMock()
    conn.cursor.return_value = cursor
    return lambda: conn


def test_execute_query_returns_rows_and_columns():
    rows = [(1, "HVAC"), (2, "Plumbing")]
    columns = ["Problem_Type_Key", "Description"]
    factory = _fake_connection_factory(rows, columns)

    result_rows, result_columns = execute_query("SELECT * FROM Dim_Problem_Type;", factory)

    assert result_rows == rows
    assert result_columns == columns


def test_execute_query_closes_connection():
    factory = _fake_connection_factory([], [])
    conn = factory()
    factory = lambda: conn

    execute_query("SELECT 1;", factory)

    conn.close.assert_called_once()


def test_format_result_as_text_with_rows():
    rows = [(1, "Emergency"), (2, "Urgent")]
    columns = ["Priority_Key", "Description"]

    text = format_result_as_text(rows, columns)

    assert "Emergency" in text
    assert "Priority_Key" in text


def test_format_result_as_text_without_rows():
    text = format_result_as_text([], ["Priority_Key", "Description"])

    assert text == "Sin resultados."
