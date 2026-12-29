"""Хендлеры бота: порядок регистрации задаёт приоритет обработки."""
from __future__ import annotations

from typing import Any

from vkbottle.bot import BotLabeler

from vk_mealdb_bot.services.meal_service import MealService
from vk_mealdb_bot.services.state_manager import StateManager

from .help import register_help_handlers
from .menu import register_fallback_handler, register_menu_handlers
from .recipes import register_recipes_handlers


def register_all_handlers(
    labeler: BotLabeler,
    service: MealService,
    states: StateManager,
    uploader: Any = None,
) -> None:
    """Регистрирует все хендлеры в порядке приоритета.

    Сначала идут команды меню и справка, затем кнопки рецептов и шаги диалога,
    последним запасной ответ на нераспознанное сообщение.
    """
    register_menu_handlers(labeler, states)
    register_help_handlers(labeler)
    register_recipes_handlers(labeler, service, states, uploader)
    register_fallback_handler(labeler, states)
