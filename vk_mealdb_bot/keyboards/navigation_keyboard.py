"""Навигационная клавиатура: назад и главное меню во время шагов диалога."""
from __future__ import annotations

from vkbottle import Keyboard, KeyboardButtonColor, Text

from .main_keyboard import CMD_BACK, CMD_MAIN_MENU


def navigation_keyboard() -> str:
    """Клавиатура шага диалога с кнопками «Назад» и «Главное меню»."""
    keyboard = Keyboard(one_time=False, inline=False)
    keyboard.add(
        Text("⬅️ Назад", {"cmd": CMD_BACK}),
        color=KeyboardButtonColor.SECONDARY,
    )
    keyboard.add(
        Text("🏠 Главное меню", {"cmd": CMD_MAIN_MENU}),
        color=KeyboardButtonColor.PRIMARY,
    )
    return keyboard.get_json()
