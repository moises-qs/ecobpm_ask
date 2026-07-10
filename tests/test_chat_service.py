from unittest.mock import MagicMock, patch

from ecobpm_chatbot.core.chat_service import ChatService
from ecobpm_chatbot.core.question_cache import QuestionCache


def _make_llm_stub(sql_response: str, natural_response: str = ""):
    llm = MagicMock()
    llm.generate_sql.return_value = sql_response
    llm.generate_response.return_value = natural_response
    return llm


def _make_service(llm, schema="ESQUEMA_DE_PRUEBA", cache=None):
    return ChatService(
        llm,
        schema=schema,
        cache=cache if cache is not None else QuestionCache(),
        logger=MagicMock(),
    )


@patch("ecobpm_chatbot.core.chat_service.format_result_as_text")
@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_returns_natural_response_on_happy_path(mock_execute_query, mock_format):
    mock_execute_query.return_value = ([(1, "HVAC")], ["Id", "Description"])
    mock_format.return_value = "tabla formateada"
    llm = _make_llm_stub(
        sql_response="SELECT TOP 10 * FROM Dim_Problem_Type;",
        natural_response="Hay 1 tipo de problema: HVAC.",
    )
    service = _make_service(llm)

    answer = service.ask("¿Qué tipos de problema existen?")

    assert answer.no_sql is False
    assert answer.no_data is False
    assert answer.sql == "SELECT TOP 10 * FROM Dim_Problem_Type;"
    assert answer.natural_response == "Hay 1 tipo de problema: HVAC."
    assert answer.row_count == 1
    llm.generate_sql.assert_called_once_with("¿Qué tipos de problema existen?", "ESQUEMA_DE_PRUEBA")
    llm.generate_response.assert_called_once_with("¿Qué tipos de problema existen?", "tabla formateada")


@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_returns_no_sql_when_llm_cannot_answer(mock_execute_query):
    llm = _make_llm_stub(sql_response="NO_SQL")
    service = _make_service(llm)

    answer = service.ask("¿Cuál es el clima de hoy?")

    assert answer.no_sql is True
    assert answer.sql is None
    assert answer.natural_response is None
    mock_execute_query.assert_not_called()


@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_returns_no_data_when_query_has_no_rows(mock_execute_query):
    mock_execute_query.return_value = ([], [])
    llm = _make_llm_stub(sql_response="SELECT * FROM Dim_Site WHERE 1=0;")
    service = _make_service(llm)

    answer = service.ask("¿Sites en Marte?")

    assert answer.no_data is True
    assert answer.sql == "SELECT * FROM Dim_Site WHERE 1=0;"
    assert answer.natural_response is None
    llm.generate_response.assert_not_called()


@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_returns_sql_error_when_generated_sql_is_invalid(mock_execute_query):
    mock_execute_query.side_effect = RuntimeError("Error ejecutando la consulta SQL: syntax error")
    llm = _make_llm_stub(sql_response="SELECT TOP 10 Cumplidos FROM Fact_Work_Order;")
    service = _make_service(llm)

    answer = service.ask("Dame un resumen del rendimiento de vendors.")

    assert answer.sql_error is not None
    assert answer.sql == "SELECT TOP 10 Cumplidos FROM Fact_Work_Order;"
    assert answer.natural_response is None
    llm.generate_response.assert_not_called()


def test_ask_does_not_cache_sql_errors():
    llm = _make_llm_stub(sql_response="SELECT TOP 10 Cumplidos FROM Fact_Work_Order;")
    cache = QuestionCache()
    with patch("ecobpm_chatbot.core.chat_service.execute_query") as mock_execute_query:
        mock_execute_query.side_effect = RuntimeError("syntax error")
        service = _make_service(llm, cache=cache)
        service.ask("Dame un resumen del rendimiento de vendors.")

    assert cache.get("Dame un resumen del rendimiento de vendors.") is None


@patch("ecobpm_chatbot.core.chat_service.format_result_as_text")
@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_uses_cache_on_repeated_question(mock_execute_query, mock_format):
    mock_execute_query.return_value = ([(1, "HVAC")], ["Id", "Description"])
    mock_format.return_value = "tabla formateada"
    llm = _make_llm_stub(
        sql_response="SELECT TOP 10 * FROM Dim_Problem_Type;",
        natural_response="Hay 1 tipo de problema: HVAC.",
    )
    cache = QuestionCache()
    service = _make_service(llm, cache=cache)

    first = service.ask("¿Qué tipos de problema existen?")
    second = service.ask("  ¿QUÉ tipos de problema existen?  ")

    assert second is first
    llm.generate_sql.assert_called_once()
    llm.generate_response.assert_called_once()
    mock_execute_query.assert_called_once()


@patch("ecobpm_chatbot.core.chat_service.execute_query")
def test_ask_logs_cache_hits_and_misses(mock_execute_query):
    mock_execute_query.return_value = ([], [])
    llm = _make_llm_stub(sql_response="NO_SQL")
    cache = QuestionCache()
    logger = MagicMock()
    service = ChatService(llm, schema="ESQUEMA_DE_PRUEBA", cache=cache, logger=logger)

    service.ask("¿Cuál es el clima de hoy?")
    service.ask("¿Cuál es el clima de hoy?")

    assert logger.log.call_count == 2
    assert logger.log.call_args_list[0].kwargs["cached"] is False
    assert logger.log.call_args_list[1].kwargs["cached"] is True
