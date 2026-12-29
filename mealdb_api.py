"""Клиент TheMealDB: тонкая обёртка над публичным API, без логики бота."""
from __future__ import annotations

import time
from typing import Any

import requests

from exceptions import APIConnectionError, APIResponseError, MealNotFoundError


class MealDBAPI:
    """Точки доступа TheMealDB с сессией, повторами и нормализацией ответа."""

    BASE_URL = "https://www.themealdb.com/api/json/v1/1"

    def __init__(
        self,
        api_key: str = "1",
        timeout: float = 15.0,
        retries: int = 3,
        session: requests.Session | None = None,
    ) -> None:
        self.api_key = api_key or "1"
        self.timeout = timeout
        self.retries = max(1, retries)
        self.session = session or requests.Session()

    def _get(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Запрос к TheMealDB с повторами и проверкой ответа."""
        url = f"{self.BASE_URL}/{endpoint}"
        query: dict[str, Any] = {"apikey": self.api_key}
        if params:
            query.update(params)
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                response = self.session.get(url, params=query, timeout=self.timeout)
                if response.status_code != 200:
                    raise APIResponseError(f"TheMealDB вернул код {response.status_code}")
                data = response.json()
                if not isinstance(data, dict):
                    raise APIResponseError("ответ TheMealDB не является объектом JSON")
                return data
            except (requests.RequestException, ValueError, APIResponseError) as error:
                last_error = error
                if attempt + 1 < self.retries:
                    time.sleep(0.5 * (attempt + 1))
        raise APIConnectionError(f"запрос к TheMealDB не удался: {last_error}")

    @staticmethod
    def _ingredients(meal: dict[str, Any]) -> list[tuple[str, str]]:
        """Список пар ингредиент и мера из полей strIngredientN и strMeasureN."""
        items: list[tuple[str, str]] = []
        for index in range(1, 21):
            name = (meal.get(f"strIngredient{index}") or "").strip()
            measure = (meal.get(f"strMeasure{index}") or "").strip()
            if name:
                items.append((name, measure))
        return items

    def _full(self, meal: dict[str, Any]) -> dict[str, Any]:
        """Нормализует полный рецепт."""
        return {
            "id": meal.get("idMeal"),
            "name": meal.get("strMeal") or "без названия",
            "category": meal.get("strCategory") or "",
            "area": meal.get("strArea") or "",
            "instructions": meal.get("strInstructions") or "",
            "thumb": meal.get("strMealThumb") or "",
            "youtube": meal.get("strYoutube") or "",
            "source": meal.get("strSource") or "",
            "ingredients": self._ingredients(meal),
        }

    def _short(self, meal: dict[str, Any]) -> dict[str, Any]:
        """Нормализует краткую карточку блюда из списка."""
        return {
            "id": meal.get("idMeal"),
            "name": meal.get("strMeal") or "без названия",
            "thumb": meal.get("strMealThumb") or "",
            "area": meal.get("strArea") or "",
        }

    def random_meal(self) -> dict[str, Any]:
        """Случайное блюдо с полным рецептом."""
        data = self._get("random.php")
        meals = data.get("meals") or []
        if not meals:
            raise MealNotFoundError("TheMealDB не вернул случайное блюдо")
        return self._full(meals[0])

    def search_by_name(self, name: str) -> list[dict[str, Any]]:
        """Поиск блюд по названию, полные рецепты."""
        data = self._get("search.php", {"s": name})
        meals = data.get("meals") or []
        return [self._full(meal) for meal in meals]

    def filter_by_ingredient(self, ingredient: str) -> list[dict[str, Any]]:
        """Блюда, в которых есть ингредиент, краткие карточки."""
        data = self._get("filter.php", {"i": ingredient})
        meals = data.get("meals") or []
        return [self._short(meal) for meal in meals]

    def filter_by_category(self, category: str) -> list[dict[str, Any]]:
        """Блюда категории, краткие карточки."""
        data = self._get("filter.php", {"c": category})
        meals = data.get("meals") or []
        return [self._short(meal) for meal in meals]

    def filter_by_area(self, area: str) -> list[dict[str, Any]]:
        """Блюда кухни страны или региона, краткие карточки."""
        data = self._get("filter.php", {"a": area})
        meals = data.get("meals") or []
        return [self._short(meal) for meal in meals]

    def lookup(self, meal_id: str) -> dict[str, Any]:
        """Полный рецепт по идентификатору блюда."""
        data = self._get("lookup.php", {"i": meal_id})
        meals = data.get("meals") or []
        if not meals:
            raise MealNotFoundError(f"блюдо {meal_id} не найдено")
        return self._full(meals[0])

    def list_categories(self) -> list[dict[str, Any]]:
        """Список категорий блюд."""
        data = self._get("categories.php")
        categories = data.get("categories") or []
        return [
            {
                "id": item.get("idCategory"),
                "name": item.get("strCategory") or "",
                "thumb": item.get("strCategoryThumb") or "",
            }
            for item in categories
        ]

    def list_areas(self) -> list[str]:
        """Список кухонь мира."""
        data = self._get("list.php", {"a": "list"})
        areas = data.get("meals") or []
        return sorted({item.get("strArea") for item in areas if item.get("strArea")})

    def close(self) -> None:
        """Закрывает сессию HTTP."""
        self.session.close()
