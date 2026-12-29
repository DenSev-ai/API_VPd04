"""Прикладные операции над TheMealDB: рецепт, списки, категории."""
from __future__ import annotations

from typing import Any

from exceptions import MealNotFoundError
from mealdb_api import MealDBAPI
from utils import ingredient_slug, normalize_search


class MealService:
    """Собирает данные TheMealDB в удобные для бота структуры."""

    def __init__(self, api: MealDBAPI) -> None:
        self.api = api

    def random(self) -> dict[str, Any]:
        """Случайный полный рецепт."""
        return self.api.random_meal()

    def by_name(self, text: str) -> dict[str, Any]:
        """Первый найденный рецепт по названию блюда."""
        name = normalize_search(text)
        if not name:
            raise MealNotFoundError("не задано название блюда")
        meals = self.api.search_by_name(name)
        if not meals:
            raise MealNotFoundError(f"по названию «{name}» ничего не найдено")
        return meals[0]

    def by_ingredient(self, text: str) -> list[dict[str, Any]]:
        """Список блюд по ингредиенту."""
        slug = ingredient_slug(text)
        if not slug:
            raise MealNotFoundError("не задан ингредиент")
        return self.api.filter_by_ingredient(slug)

    def by_category(self, text: str) -> list[dict[str, Any]]:
        """Список блюд по категории."""
        category = normalize_search(text)
        if not category:
            raise MealNotFoundError("не задана категория")
        return self.api.filter_by_category(category)

    def categories(self) -> list[dict[str, Any]]:
        """Список категорий TheMealDB."""
        return self.api.list_categories()

    def lookup(self, meal_id: str) -> dict[str, Any]:
        """Полный рецепт по идентификатору блюда."""
        return self.api.lookup(meal_id)
