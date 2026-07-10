import pyodbc

from ecobpm_chatbot.config import get_settings


def get_connection() -> pyodbc.Connection:
    """Retorna una conexión pyodbc a DW_ECOBPM usando Windows Authentication."""
    settings = get_settings()
    connection_string = (
        f"DRIVER={{{settings.db_driver}}};"
        f"SERVER={settings.db_server};"
        f"DATABASE={settings.db_name};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    try:
        return pyodbc.connect(connection_string, timeout=10)
    except pyodbc.Error as e:
        raise ConnectionError(f"No se pudo conectar a SQL Server: {e}") from e
