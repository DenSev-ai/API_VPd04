"""Самопроверка проекта TheMealDB без сети.

HTTP-сессия TheMealDB подменяется заглушкой, проверяются нормализация ответов,
MealService, форматирование, клавиатуры и настройки. Запуск: python checks.py.
"""
from __future__ import annotations

import asyncio
import os

import console
import config
from exceptions import MealNotFoundError
from mealdb_api import MealDBAPI
from utils import ingredient_slug, normalize_search, split_text
from vkbottle.dispatch.dispenser import BuiltinStateDispenser
from vk_mealdb_bot.keyboards import main_menu_keyboard, navigation_keyboard
from vk_mealdb_bot.services.formatter import format_categories, format_meal, format_meal_list
from vk_mealdb_bot.services.meal_service import MealService
from vk_mealdb_bot.services.state_manager import BotStates, StateManager

SAMPLE_MEAL = {
    "idMeal": "52771",
    "strMeal": "Spicy Arrabiata Penne",
    "strCategory": "Pasta",
    "strArea": "Italian",
    "strInstructions": "Boil pasta. Make sauce. Mix.",
    "strMealThumb": "https://www.themealdb.com/images/media/meals/ustsqw1468250014.jpg",
    "strYoutube": "https://www.youtube.com/watch?v=1IszT_guI08",
    "strSource": "",
    "strIngredient1": "penne rigate",
    "strMeasure1": "1 pound",
    "strIngredient2": "olive oil",
    "strMeasure2": "1/4 cup",
    "strIngredient3": "garlic",
    "strMeasure3": "3 cloves",
    "strIngredient4": "",
    "strMeasure4": "",
}
SAMPLE_SHORT = {
    "idMeal": "52959",
    "strMeal": "Baked salmon with fennel & tomatoes",
    "strMealThumb": "https://example.invalid/1.jpg",
    "strArea": "British",
}
SAMPLE_CATEGORIES = {
    "categories": [
        {"idCategory": "1", "strCategory": "Beef", "strCategoryThumb": "https://example.invalid/b.jpg"},
        {"idCategory": "2", "strCategory": "Seafood", "strCategoryThumb": "https://example.invalid/s.jpg"},
    ]
}


class StubResponse:
    """Минимальный ответ HTTP с методом json()."""

    def __init__(self, payload: dict) -> None:
        self._payload = payload
        self.status_code = 200

    def json(self) -> dict:
        return self._payload


class StubSession:
    """Возвращает заготовленные ответы по имени эндпоинта в URL."""

    def __init__(self) -> None:
        self.closed = False
        self.calls = 0

    def get(self, url: str, params: dict | None = None, timeout: float | None = None) -> StubResponse:
        self.calls += 1
        if url.endswith("random.php"):
            return StubResponse({"meals": [SAMPLE_MEAL]})
        if url.endswith("search.php"):
            return StubResponse({"meals": [SAMPLE_MEAL] if (params or {}).get("s") else None})
        if url.endswith("filter.php"):
            return StubResponse({"meals": [SAMPLE_SHORT]})
        if url.endswith("lookup.php"):
            return StubResponse({"meals": [SAMPLE_MEAL]})
        if url.endswith("categories.php"):
            return StubResponse(SAMPLE_CATEGORIES)
        if url.endswith("list.php"):
            return StubResponse({"meals": [{"strArea": "Italian"}, {"strArea": "British"}]})
        return StubResponse({"meals": None})

    def close(self) -> None:
        self.closed = True


class Checker:
    """Считает пройденные и проваленные проверки."""

    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0

    def ok(self, name: str, condition: bool, detail: str = "") -> None:
        if condition:
            self.passed += 1
            print(f"  PASS  {name}")
        else:
            self.failed += 1
            print(f"  FAIL  {name} {detail}")


def raises(func, exc: type[Exception]) -> bool:
    """True, если вызов поднимает ожидаемое исключение."""
    try:
        func()
    except exc:
        return True
    return False


async def _pick_roundtrip() -> bool:
    """Проверяет запись и чтение списка блюд в payload состояния."""
    manager = StateManager(BuiltinStateDispenser())
    await manager.set_state(1, BotStates.WAITING_PICK, items=[{"id": "52771", "name": "x"}])
    payload = await manager.get_payload(1)
    return (payload.get("items") or [{}])[0].get("id") == "52771"


def main() -> int:
    """Запуск самопроверки, код возврата 0 только при всех пройденных проверках."""
    console.setup()
    print("Самопроверка проекта TheMealDB (офлайн)\n")
    c = Checker()
    session = StubSession()
    api = MealDBAPI(api_key="1", timeout=5, retries=1, session=session)
    service = MealService(api)

    c.ok("нормализация ингредиентов", len(api._full(SAMPLE_MEAL)["ingredients"]) == 3)
    c.ok("случайное блюдо", service.random()["name"] == "Spicy Arrabiata Penne")
    c.ok("поиск по названию", service.by_name("arrabiata")["id"] == "52771")
    c.ok("фильтр по ингредиенту", service.by_ingredient("chicken breast")[0]["id"] == "52959")
    c.ok("фильтр по категории", service.by_category("Pasta")[0]["name"].startswith("Baked"))
    c.ok("категории", len(service.categories()) == 2)
    c.ok("кухни мира", api.list_areas() == ["British", "Italian"])
    c.ok("lookup", api.lookup("52771")["category"] == "Pasta")
    c.ok("lookup через сервис", service.lookup("52771")["name"] == "Spicy Arrabiata Penne")
    c.ok("выбор из списка: payload", asyncio.run(_pick_roundtrip()))
    c.ok("пустое название", raises(lambda: service.by_name(""), MealNotFoundError))
    c.ok("пустой ингредиент", raises(lambda: service.by_ingredient("   "), MealNotFoundError))

    meal = service.random()
    text = format_meal(meal)
    c.ok("карточка содержит название", "Spicy Arrabiata Penne" in text)
    c.ok("карточка содержит ингредиенты", "garlic" in text and "3 cloves" in text)
    c.ok("карточка содержит кухню", "Italian" in text)
    c.ok("список блюд", format_meal_list(service.by_category("Pasta"), "Блюда").startswith("Блюда: найдено"))
    c.ok("категории строкой", "Seafood" in format_categories(service.categories()))

    menu = main_menu_keyboard()
    nav = navigation_keyboard()
    c.ok("меню: 4 команды с кнопками", all(cmd in menu for cmd in ("random", "search", "ingredient", "category")))
    c.ok("навигация", "back" in nav and "main_menu" in nav)
    c.ok("split_text короткий", split_text("abc") == ["abc"])
    c.ok("split_text делит", len(split_text("a\n" * 5000, limit=100)) > 1)
    c.ok("slug ингредиента", ingredient_slug("  Chicken Breast ") == "chicken_breast")
    c.ok("normalize", normalize_search("  Pasta  ") == "Pasta")

    os.environ["MEALDB_TIMEOUT"] = "9"
    try:
        c.ok("настройки: timeout из env", config.load_settings().request_timeout == 9.0)
    finally:
        os.environ.pop("MEALDB_TIMEOUT", None)

    session.close()
    c.ok("сессия закрыта", session.closed)

    total = c.passed + c.failed
    print(f"\nИтог: пройдено {c.passed} из {total}")
    return 0 if c.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

