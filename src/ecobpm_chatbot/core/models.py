from dataclasses import dataclass


@dataclass
class ChatAnswer:
    sql: str | None
    natural_response: str | None
    no_sql: bool = False
    no_data: bool = False
    row_count: int | None = None
    sql_error: str | None = None
