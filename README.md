# ECOBPM Assistant

Chatbot analítico en consola que permite consultar el Data Warehouse `DW_ECOBPM` en lenguaje natural, usando Groq (Llama 3.3 70B) para traducir preguntas a SQL y explicar los resultados en español.

## Estructura

```
src/ecobpm_chatbot/
├── config.py     # Settings: lee variables de .env
├── db/           # Conexión a SQL Server (pyodbc, Windows Auth)
├── llm/          # Esquema del DW y cliente de Groq
├── query/        # Ejecución de SQL y formateo de resultados
├── core/         # Orquestación del flujo (sin I/O de consola)
└── cli/          # Loop de consola con colorama
tests/            # Tests unitarios con mocks (no requieren DB ni API real)
main.py           # Entry point
```

## Instalación

```bash
pip install -r requirements.txt
pip install -e .
```

## Configuración

Copia `.env.example` a `.env` (ya existe con valores por defecto) y agrega tu `GROQ_API_KEY` obtenida gratis en https://console.groq.com/keys

La conexión a SQL Server usa Windows Authentication contra `(local)` — no requiere usuario ni contraseña.

## Ejecutar

```bash
python main.py
```

Si las tildes/ñ se ven como caracteres inválidos en `cmd.exe` clásico, ejecuta antes `chcp 65001` (Windows Terminal / PowerShell moderno no lo necesitan).

## Tests

```bash
pytest
```
