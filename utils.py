"""Вспомогательные функции: нормализация запросов и разбиение текста."""
from __future__ import annotations


def normalize_search(text: str) -> str:
    """Обрезает пробелы для поиска по названию блюда или категории."""
    return (text or "").strip()


def ingredient_slug(text: str) -> str:
    """Приводит ингредиент к виду TheMealDB через подчёркивания вместо пробелов."""
    return "_".join((text or "").strip().lower().split())


def split_text(text: str, limit: int = 3800) -> list[str]:
    """Делит длинный текст на части по границам строк под лимит сообщения ВК."""
    text = (text or "").strip()
    if len(text) <= limit:
        return [text]
    parts: list[str] = []
    current: list[str] = []
    size = 0
    for line in text.splitlines():
        if size + len(line) + 1 > limit and current:
            parts.append("\n".join(current))
            current = []
            size = 0
        current.append(line)
        size += len(line) + 1
    if current:
        parts.append("\n".join(current))
    return parts
