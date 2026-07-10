from ecobpm_chatbot.core.conversation_logger import ConversationLogger
from ecobpm_chatbot.core.models import ChatAnswer
from ecobpm_chatbot.core.question_cache import QuestionCache
from ecobpm_chatbot.llm.groq_client import GroqClient
from ecobpm_chatbot.llm.prompts import NO_SQL_MARKER
from ecobpm_chatbot.llm.schema_context import DW_SCHEMA
from ecobpm_chatbot.query.executor import execute_query, format_result_as_text


class ChatService:
    """Orquesta el flujo pregunta -> SQL -> ejecución -> respuesta, sin I/O de consola."""

    def __init__(
        self,
        llm_client: GroqClient,
        schema: str = DW_SCHEMA,
        cache: QuestionCache | None = None,
        logger: ConversationLogger | None = None,
    ):
        self._llm_client = llm_client
        self._schema = schema
        self._cache = cache if cache is not None else QuestionCache()
        self._logger = logger if logger is not None else ConversationLogger()

    def ask(self, user_question: str) -> ChatAnswer:
        cached_answer = self._cache.get(user_question)
        if cached_answer is not None:
            self._logger.log(user_question, cached_answer, cached=True)
            return cached_answer

        answer = self._resolve(user_question)

        if answer.sql_error is None:
            self._cache.set(user_question, answer)
        self._logger.log(user_question, answer, cached=False)
        return answer

    def _resolve(self, user_question: str) -> ChatAnswer:
        sql = self._llm_client.generate_sql(user_question, self._schema)

        if sql.strip() == NO_SQL_MARKER:
            return ChatAnswer(sql=None, natural_response=None, no_sql=True)

        try:
            rows, columns = execute_query(sql)
        except RuntimeError as e:
            return ChatAnswer(sql=sql, natural_response=None, sql_error=str(e))

        if not rows:
            return ChatAnswer(sql=sql, natural_response=None, no_data=True, row_count=0)

        result_text = format_result_as_text(rows, columns)
        natural_response = self._llm_client.generate_response(user_question, result_text)

        return ChatAnswer(sql=sql, natural_response=natural_response, row_count=len(rows))
