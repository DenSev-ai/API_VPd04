"""Настройка консоли проекта: UTF-8 при перенаправлении вывода.

При перенаправлении stdout в файл Python берёт кодировку локали, и кириллица
превращается в знаки вопроса. Функция setup() один раз за процесс переключает
перенаправленные stdout и stderr на UTF-8.
"""
import sys

_configured = False


def setup() -> None:
    """Переключить перенаправленные stdout и stderr на UTF-8."""
    global _configured
    if _configured:
        return
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    _configured = True
