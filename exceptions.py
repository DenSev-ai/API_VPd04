"""Ошибки клиента TheMealDB и настроек проекта."""
from __future__ import annotations


class MealDBError(Exception):
    """Базовая ошибка проекта."""


class ConfigError(MealDBError):
    """Не заданы обязательные переменные окружения."""


class APIConnectionError(MealDBError):
    """Сеть недоступна или запрос не удался после повторов."""


class APIResponseError(MealDBError):
    """TheMealDB вернул неожиданный ответ."""


class MealNotFoundError(MealDBError):
    """По запросу не найдено ни одного блюда."""
