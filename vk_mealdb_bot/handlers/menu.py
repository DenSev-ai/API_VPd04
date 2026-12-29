"""Команды меню: запуск, возврат, главное меню и запасной ответ."""
from __future__ import annotations

from vkbottle.bot import BotLabeler, Message

from vk_mealdb_bot.keyboards import (
    CMD_BACK,
    CMD_MAIN_MENU,
    main_menu_keyboard,
)
from vk_mealdb_bot.services.formatter import (
    MENU_BACK_TEXT,
    NO_COMMAND_TEXT,
    WELCOME_TEXT,
    format_help,
)
from vk_mealdb_bot.services.state_manager import StateManager

START_TEXTS = ["начать", "start", "/start", "привет", "меню", "menu"]


def register_menu_handlers(labeler: BotLabeler, states: StateManager) -> None:
    """Старт и возврат в меню. Регистрируется раньше шагов диалога."""

    @labeler.message(text=START_TEXTS)
    async def start(message: Message) -> None:
        await states.reset(message.peer_id)
        await message.answer(WELCOME_TEXT, keyboard=main_menu_keyboard())

    @labeler.message(payload_map={"cmd": CMD_BACK})
    async def back(message: Message) -> None:
        await states.reset(message.peer_id)
        await message.answer(MENU_BACK_TEXT, keyboard=main_menu_keyboard())

    @labeler.message(payload_map={"cmd": CMD_MAIN_MENU})
    async def main_menu(message: Message) -> None:
        await states.reset(message.peer_id)
        await message.answer(WELCOME_TEXT, keyboard=main_menu_keyboard())


def register_fallback_handler(labeler: BotLabeler, states: StateManager) -> None:
    """Ответ на нераспознанное сообщение. Регистрируется последним."""

    @labeler.message()
    async def fallback(message: Message) -> None:
        await states.reset(message.peer_id)
        await message.answer(
            NO_COMMAND_TEXT + "\n" + format_help(),
            keyboard=main_menu_keyboard(),
        )
