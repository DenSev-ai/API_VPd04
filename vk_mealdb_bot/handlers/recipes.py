"""Случайное блюдо, поиск по названию, ингредиенту и категории."""
from __future__ import annotations

from typing import Any

from vkbottle.bot import BotLabeler, Message

from exceptions import MealDBError
from utils import split_text
from vk_mealdb_bot.handlers.rules import is_plain_text
from vk_mealdb_bot.keyboards import (
    CMD_CATEGORY,
    CMD_INGREDIENT,
    CMD_RANDOM,
    CMD_SEARCH,
    main_menu_keyboard,
    navigation_keyboard,
)
from vk_mealdb_bot.services.formatter import (
    CATEGORY_EMPTY_TEXT,
    CATEGORY_PROMPT,
    INGREDIENT_EMPTY_TEXT,
    INGREDIENT_PROMPT,
    SEARCH_EMPTY_TEXT,
    SEARCH_PROMPT,
    format_categories,
    format_error,
    format_meal,
    format_meal_list,
)
from vk_mealdb_bot.services.meal_service import MealService
from vk_mealdb_bot.services.photos import try_upload_photo
from vk_mealdb_bot.services.state_manager import BotStates, StateManager


async def _answer_meal(message: Message, meal: dict[str, Any], uploader: Any) -> None:
    """Отправляет карточку рецепта, по возможности вложением с фото."""
    text = format_meal(meal)
    attachment = None
    if uploader is not None and meal.get("thumb"):
        attachment = await try_upload_photo(uploader, meal["thumb"], message.peer_id)
    chunks = split_text(text)
    last = len(chunks) - 1
    for index, chunk in enumerate(chunks):
        kwargs: dict[str, Any] = {}
        if index == last:
            kwargs["keyboard"] = main_menu_keyboard()
        if index == 0 and attachment:
            kwargs["attachment"] = attachment
        await message.answer(chunk, **kwargs)


def register_recipes_handlers(
    labeler: BotLabeler, service: MealService, states: StateManager, uploader: Any
) -> None:
    """Кнопки рецептов и шаги WAITING_SEARCH, WAITING_INGREDIENT, WAITING_CATEGORY."""

    @labeler.message(payload_map={"cmd": CMD_RANDOM})
    async def random_meal(message: Message) -> None:
        await states.reset(message.peer_id)
        try:
            meal = service.random()
        except (MealDBError, ValueError) as error:
            await message.answer(format_error(error), keyboard=main_menu_keyboard())
            return
        await _answer_meal(message, meal, uploader)

    @labeler.message(payload_map={"cmd": CMD_SEARCH})
    async def ask_search(message: Message) -> None:
        await states.set_state(message.peer_id, BotStates.WAITING_SEARCH)
        await message.answer(SEARCH_PROMPT, keyboard=navigation_keyboard())

    @labeler.message(payload_map={"cmd": CMD_INGREDIENT})
    async def ask_ingredient(message: Message) -> None:
        await states.set_state(message.peer_id, BotStates.WAITING_INGREDIENT)
        await message.answer(INGREDIENT_PROMPT, keyboard=navigation_keyboard())

    @labeler.message(payload_map={"cmd": CMD_CATEGORY})
    async def ask_category(message: Message) -> None:
        await states.set_state(message.peer_id, BotStates.WAITING_CATEGORY)
        try:
            text = format_categories(service.categories())
        except (MealDBError, ValueError):
            text = CATEGORY_PROMPT
        await message.answer(text + "\n" + CATEGORY_PROMPT, keyboard=navigation_keyboard())

    @labeler.message(state=BotStates.WAITING_SEARCH, func=is_plain_text)
    async def search_by_name(message: Message) -> None:
        await states.reset(message.peer_id)
        text = (message.text or "").strip()
        if not text:
            await message.answer(SEARCH_EMPTY_TEXT, keyboard=main_menu_keyboard())
            return
        try:
            meal = service.by_name(text)
        except (MealDBError, ValueError) as error:
            await message.answer(format_error(error), keyboard=main_menu_keyboard())
            return
        await _answer_meal(message, meal, uploader)

    @labeler.message(state=BotStates.WAITING_INGREDIENT, func=is_plain_text)
    async def ingredient_search(message: Message) -> None:
        await states.reset(message.peer_id)
        text = (message.text or "").strip()
        if not text:
            await message.answer(INGREDIENT_EMPTY_TEXT, keyboard=main_menu_keyboard())
            return
        try:
            items = service.by_ingredient(text)
        except (MealDBError, ValueError) as error:
            await message.answer(format_error(error), keyboard=main_menu_keyboard())
            return
        await message.answer(
            format_meal_list(items, "Блюда по ингредиенту"),
            keyboard=main_menu_keyboard(),
        )

    @labeler.message(state=BotStates.WAITING_CATEGORY, func=is_plain_text)
    async def category_search(message: Message) -> None:
        await states.reset(message.peer_id)
        text = (message.text or "").strip()
        if not text:
            await message.answer(CATEGORY_EMPTY_TEXT, keyboard=main_menu_keyboard())
            return
        try:
            items = service.by_category(text)
        except (MealDBError, ValueError) as error:
            await message.answer(format_error(error), keyboard=main_menu_keyboard())
            return
        await message.answer(
            format_meal_list(items, "Блюда категории"),
            keyboard=main_menu_keyboard(),
        )
