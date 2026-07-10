import pyodbc
from tabulate import tabulate

from ecobpm_chatbot.db.connection import get_connection


def execute_query(sql: str, connection_factory=get_connection) -> tuple[list, list]:
    """
    Ejecuta una query SQL en DW_ECOBPM.
    Retorna (filas, nombres_de_columnas).
    """
    conn = connection_factory()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description] if cursor.description else []
        rows = cursor.fetchall()
        return rows, columns
    except pyodbc.Error as e:
        raise RuntimeError(f"Error ejecutando la consulta SQL: {e}") from e
    finally:
        conn.close()


def format_result_as_text(rows: list, columns: list) -> str:
    """Convierte el resultado de la query a texto tabular usando tabulate."""
    if not rows:
        return "Sin resultados."
    data = [list(row) for row in rows]
    return tabulate(data, headers=columns, tablefmt="grid")
