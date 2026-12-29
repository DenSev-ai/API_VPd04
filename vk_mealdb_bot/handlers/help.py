"""Кнопка и команда «Помощь»."""
from __future__ import annotations

from vkbottle.bot import BotLabeler, Message

from vk_mealdb_bot.keyboards import CMD_HELP, main_menu_keyboard
from vk_mealdb_bot.services.formatter import format_help

HELP_TEXTS = ["помощь", "help", "/help", "справка"]


def register_help_handlers(labeler: BotLabeler) -> None:
    """Справка по кнопке и текстом. Активный шаг диалога при этом не сбрасывается."""

    @labeler.message(text=HELP_TEXTS)
    async def help_text(message: Message) -> None:
        await message.answer(format_help(), keyboard=main_menu_keyboard())

    @labeler.message(payload_map={"cmd": CMD_HELP})
    async def help_button(message: Message) -> None:
        await message.answer(format_help(), keyboard=main_menu_keyboard())
