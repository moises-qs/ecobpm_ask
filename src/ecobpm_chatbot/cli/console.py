import sys

from colorama import Fore, Style, init

from ecobpm_chatbot.config import get_settings
from ecobpm_chatbot.core.chat_service import ChatService
from ecobpm_chatbot.llm.groq_client import GroqClient

EXIT_WORDS = {"salir", "exit", "quit", ""}


def _force_utf8_console() -> None:
    """Evita que las tildes/ñ se muestren como caracteres inválidos en la consola de Windows."""
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def _print_header() -> None:
    print(Fore.CYAN + "=" * 60)
    print(Fore.CYAN + "  ECOBPM Assistant - Techno Global Inc.")
    print(Fore.CYAN + "  Consulta tu Data Warehouse en lenguaje natural")
    print(Fore.CYAN + "=" * 60)
    print(Fore.YELLOW + "  Base de datos: DW_ECOBPM | Período: Mar-Jun 2026")
    print(Fore.CYAN + "=" * 60)
    print()


def main() -> None:
    _force_utf8_console()
    init(autoreset=True)
    settings = get_settings()
    chat_service = ChatService(GroqClient(api_key=settings.groq_api_key))

    _print_header()

    while True:
        user_input = input(Fore.GREEN + "Tu: " + Style.RESET_ALL).strip()

        if user_input.lower() in EXIT_WORDS:
            print(Fore.CYAN + "\nECOBPM Assistant cerrado. Hasta pronto.")
            break

        try:
            print(Fore.YELLOW + "Consultando datos...")
            answer = chat_service.ask(user_input)

            if answer.no_sql:
                print(Fore.RED + "ECOBPM: No tengo datos suficientes para responder esa pregunta.")
                print()
                continue

            if answer.no_data:
                print(Fore.RED + "ECOBPM: No se encontraron registros para esa consulta.")
                print()
                continue

            if answer.sql_error:
                print(Fore.RED + "ECOBPM: No pude generar una consulta válida para esa pregunta. Intenta reformularla.")
                print()
                continue

            print(Fore.BLUE + "\nECOBPM: " + Style.RESET_ALL + answer.natural_response)
            print()

        except ConnectionError as e:
            print(Fore.RED + f"Error de conexión: {e}")
            break
        except Exception as e:
            print(Fore.RED + f"ECOBPM: Ocurrió un error inesperado: {e}")
            print()


if __name__ == "__main__":
    main()
