import time

from groq import Groq, RateLimitError

from ecobpm_chatbot.llm.prompts import RESPONSE_SYSTEM_INSTRUCTION, SQL_SYSTEM_INSTRUCTION

MODEL_NAME = "llama-3.3-70b-versatile"
MAX_RETRIES = 3
DEFAULT_RETRY_SECONDS = 20.0


def _extract_retry_delay_seconds(error: RateLimitError) -> float:
    retry_after = error.response.headers.get("retry-after")
    return float(retry_after) + 1 if retry_after else DEFAULT_RETRY_SECONDS


def _complete_with_retry(client: Groq, model: str, system_instruction: str, prompt: str) -> str:
    messages = [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": prompt},
    ]
    for attempt in range(MAX_RETRIES):
        try:
            result = client.chat.completions.create(model=model, messages=messages)
            return result.choices[0].message.content.strip()
        except RateLimitError as e:
            if attempt == MAX_RETRIES - 1:
                raise
            time.sleep(_extract_retry_delay_seconds(e))


class GroqClient:
    """Encapsula la comunicación con la API de Groq."""

    def __init__(self, api_key: str, model_name: str = MODEL_NAME):
        self._client = Groq(api_key=api_key)
        self._model_name = model_name

    def generate_sql(self, user_question: str, schema: str) -> str:
        """Envía el esquema del DW y la pregunta del usuario a Groq y retorna el SQL generado."""
        prompt = f"{schema}\n\nPregunta del usuario: {user_question}"
        return _complete_with_retry(self._client, self._model_name, SQL_SYSTEM_INSTRUCTION, prompt)

    def generate_response(self, user_question: str, sql_result: str) -> str:
        """Envía la pregunta original y el resultado de la query a Groq y retorna la respuesta en español."""
        prompt = (
            f"Pregunta original: {user_question}\n\n"
            f"Resultado de la consulta:\n{sql_result}"
        )
        return _complete_with_retry(self._client, self._model_name, RESPONSE_SYSTEM_INSTRUCTION, prompt)
