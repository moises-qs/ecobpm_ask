from ecobpm_chatbot.core.models import ChatAnswer
from ecobpm_chatbot.core.question_cache import QuestionCache


def test_get_returns_none_when_question_not_cached():
    cache = QuestionCache()

    assert cache.get("¿Qué vendor tiene más órdenes?") is None


def test_set_then_get_returns_the_same_answer():
    cache = QuestionCache()
    answer = ChatAnswer(sql="SELECT 1;", natural_response="Una respuesta.")

    cache.set("¿Qué vendor tiene más órdenes?", answer)

    assert cache.get("¿Qué vendor tiene más órdenes?") is answer


def test_get_is_case_and_whitespace_insensitive():
    cache = QuestionCache()
    answer = ChatAnswer(sql="SELECT 1;", natural_response="Una respuesta.")

    cache.set("¿Qué vendor tiene más órdenes?", answer)

    assert cache.get("  ¿QUÉ vendor   tiene más órdenes?  ") is answer


def test_different_questions_do_not_collide():
    cache = QuestionCache()
    answer_a = ChatAnswer(sql="SELECT 1;", natural_response="Respuesta A")
    answer_b = ChatAnswer(sql="SELECT 2;", natural_response="Respuesta B")

    cache.set("pregunta A", answer_a)
    cache.set("pregunta B", answer_b)

    assert cache.get("pregunta A") is answer_a
    assert cache.get("pregunta B") is answer_b
