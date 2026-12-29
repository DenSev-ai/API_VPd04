"""Оформление ответов бота с карточками рецептов, списками и пояснениями.

Модуль не знает про ВКонтакте и TheMealDB: на вход приходят словари из
MealService и MealDBAPI, на выходе готовый текст сообщения.
"""
from __future__ import annotations

from typing import Any

WELCOME_TEXT = (
    "Привет! Это кулинарный бот сообщества.\n"
    "Случайное блюдо, поиск по названию, рецепты по ингредиенту и категории "
    "открываются кнопками ниже."
)
MENU_BACK_TEXT = "Главное меню. Функции открываются кнопками ниже."
SEARCH_PROMPT = "Название блюда сообщением, например Arrabiata."
SEARCH_EMPTY_TEXT = "Пустой ввод. Название блюда сообщением, например Arrabiata."
INGREDIENT_PROMPT = "Ингредиент сообщением, например chicken или chicken_breast."
INGREDIENT_EMPTY_TEXT = "Пустой ввод. Ингредиент сообщением, например chicken."
PICK_PROMPT = "Ответьте номером блюда из списка, например 3."
PICK_INVALID = "Нужен номер блюда из списка."
CATEGORY_PROMPT = "Категория сообщением, например Seafood. Список категорий в сообщении ниже."
CATEGORY_EMPTY_TEXT = "Пустой ввод. Категория сообщением, например Seafood."
NO_COMMAND_TEXT = "Команда не распознана. Функции открываются кнопками ниже."


def format_help() -> str:
    """Справка по функциям бота."""
    return (
        "ℹ️ Помощь\n"
        "🎲 Случайное блюдо — рецепт одного блюда с фото.\n"
        "🔎 Поиск по названию — название блюда сообщением.\n"
        "🍽 По ингредиенту — ингредиент сообщением, например chicken.\n"
        "📂 Категории — категория сообщением, например Seafood.\n"
        "Текстом работают команды начать, меню, помощь."
    )


def format_error(error: Exception) -> str:
    """Сообщение об ошибке без стектрейса."""
    return f"Не удалось получить данные. Причина: {error}"


def _ingredients_lines(meal: dict[str, Any]) -> list[str]:
    """Строки списка ингредиентов с мерами."""
    items = meal.get("ingredients") or []
    if not items:
        return ["🧺 Ингредиенты: нет данных"]
    lines = ["🧺 Ингредиенты:"]
    for name, measure in items:
        lines.append(f"  • {name} — {measure}" if measure else f"  • {name}")
    return lines


def format_meal(meal: dict[str, Any], limit: int = 2600) -> str:
    """Полная карточка рецепта с ингредиентами и шагами приготовления."""
    title = meal.get("name") or "без названия"
    meta = []
    if meal.get("category"):
        meta.append(meal["category"])
    if meal.get("area"):
        meta.append(meal["area"])
    lines = [f"🍲 {title}"]
    if meta:
        lines.append("🏷 " + ", ".join(meta))
    lines.extend(_ingredients_lines(meal))
    instructions = (meal.get("instructions") or "").strip()
    if instructions:
        if len(instructions) > limit:
            instructions = instructions[:limit].rstrip() + "…"
        lines.append("👩🍳 Приготовление:")
        lines.append(instructions)
    if meal.get("youtube"):
        lines.append(f"🎬 Видео: {meal['youtube']}")
    if meal.get("source"):
        lines.append(f"🔗 Источник: {meal['source']}")
    return "\n".join(lines)


def format_meal_list(items: list[dict[str, Any]], title: str, limit: int = 12) -> str:
    """Нумерованный список кратких карточек блюд."""
    if not items:
        return f"{title}: ничего не найдено."
    lines = [f"{title}: найдено {len(items)}."]
    for index, item in enumerate(items[:limit], start=1):
        area = f" ({item['area']})" if item.get("area") else ""
        lines.append(f"{index}. {item.get('name')}{area}")
    if len(items) > limit:
        lines.append(f"…и ещё {len(items) - limit}. Уточните запрос.")
    return "\n".join(lines)


def format_categories(categories: list[dict[str, Any]]) -> str:
    """Строка со списком категорий через запятую."""
    names = [item.get("name") for item in categories if item.get("name")]
    if not names:
        return "Категории недоступны."
    return "📂 Категории TheMealDB: " + ", ".join(names)
