"""Сборка клиента TheMealDB из настроек .env."""
from __future__ import annotations

from config import Settings, load_settings
from mealdb_api import MealDBAPI


def build_mealdb_api(settings: Settings | None = None) -> MealDBAPI:
    """Создаёт готовый к работе MealDBAPI с ключом из .env."""
    settings = settings or load_settings(require_vk=False)
    return MealDBAPI(
        api_key=settings.mealdb_api_key,
        timeout=settings.request_timeout,
        retries=settings.request_retries,
    )
