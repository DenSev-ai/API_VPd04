"""Главное меню кулинарного бота: кнопки с payload и цветами."""
from __future__ import annotations

from vkbottle import Keyboard, KeyboardButtonColor, Text

CMD_RANDOM = "random"
CMD_SEARCH = "search"
CMD_INGREDIENT = "ingredient"
CMD_CATEGORY = "category"
CMD_HELP = "help"
CMD_BACK = "back"
CMD_MAIN_MENU = "main_menu"


def main_menu_keyboard() -> str:
    """Клавиатура главного меню, обычная (не inline), без закрытия после нажатия.

    Кнопки: случайное блюдо, поиск по названию, поиск по ингредиенту,
    категории и помощь.
    """
    keyboard = Keyboard(one_time=False, inline=False)
    keyboard.add(
        Text("🎲 Случайное блюдо", {"cmd": CMD_RANDOM}),
        color=KeyboardButtonColor.POSITIVE,
    )
    keyboard.add(
        Text("🔎 Поиск по названию", {"cmd": CMD_SEARCH}),
        color=KeyboardButtonColor.PRIMARY,
    )
    keyboard.row()
    keyboard.add(
        Text("🍽 По ингредиенту", {"cmd": CMD_INGREDIENT}),
        color=KeyboardButtonColor.PRIMARY,
    )
    keyboard.add(
        Text("📂 Категории", {"cmd": CMD_CATEGORY}),
        color=KeyboardButtonColor.PRIMARY,
    )
    keyboard.row()
    keyboard.add(
        Text("ℹ️ Помощь", {"cmd": CMD_HELP}),
        color=KeyboardButtonColor.SECONDARY,
    )
    return keyboard.get_json()
