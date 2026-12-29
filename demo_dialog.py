"""Демонстрационный прогон диалога бота без подключения к ВКонтакте.

Скрипт собирает настоящего бота и прогоняет сценарий через роутер vkbottle.
Транспорт ВКонтакте подменён классом FakeApi из bot_dialog.py, данные блюд
приходят из живого TheMealDB.

Запуск: python demo_dialog.py
Результат сохраняется в docs/bot_dialog_demo.txt.
"""
from __future__ import annotations

import asyncio
import dataclasses
import sys

import console
from bot_dialog import DialogRunner
from client import build_mealdb_api
from config import load_settings
from vk_mealdb_bot.bot import build_bot, quiet_logging
from vk_mealdb_bot.keyboards import main_menu_keyboard
from vk_mealdb_bot.services.meal_service import MealService


async def step(
    runner: DialogRunner,
    action: str,
    *,
    text: str = "",
    label: str = "",
    keyboard: str = "",
) -> None:
    """Отправляет действие пользователя и печатает ответ бота."""
    if label:
        answers = await runner.press(label, keyboard)
    else:
        answers = await runner.send(text)
    print(f"Пользователь: {action}")
    for item in answers:
        lines = str(item.get("message", "")).splitlines() or [""]
        print(f"Бот: {lines[0]}")
        for line in lines[1:]:
            print(f"     {line}")
    print()


async def play() -> int:
    """Сценарий: меню, четыре кнопки-функции, помощь и запасной ответ."""
    settings = dataclasses.replace(
        load_settings(require_vk=False),
        vk_bot_token="offline-token",
        send_photo=False,
    )
    service = MealService(build_mealdb_api(settings))
    bot, _service, _tracker, _states = build_bot(settings, service=service)
    runner = DialogRunner(bot)
    menu = main_menu_keyboard()

    print("=== Офлайн-прогон диалога: роутер vkbottle, транспорт ВКонтакте подменён ===")
    print("Данные блюд живые, из TheMealDB. Кнопки берутся из клавиатуры бота.")
    print()

    await step(runner, "пишет «начать»", text="начать")
    await step(runner, "нажимает «🎲 Случайное блюдо»", label="🎲", keyboard=menu)
    await step(runner, "нажимает «🔎 Поиск по названию»", label="🔎", keyboard=menu)
    await step(runner, "пишет «arrabiata»", text="arrabiata")
    await step(runner, "нажимает «🍽 По ингредиенту»", label="🍽", keyboard=menu)
    await step(runner, "пишет «chicken»", text="chicken")
    await step(runner, "выбирает блюдо номером «3»", text="3")
    await step(runner, "нажимает «📂 Категории»", label="📂", keyboard=menu)
    await step(runner, "пишет «Seafood»", text="Seafood")
    await step(runner, "выбирает блюдо номером «2»", text="2")
    await step(runner, "нажимает «ℹ️ Помощь»", label="ℹ️", keyboard=menu)
    await step(runner, "пишет «абракадабра»", text="абракадабра")

    service.api.close()
    return 0


def main() -> int:
    """Запуск прогона. Служебный журнал vkbottle на время демонстрации выключен."""
    console.setup()
    quiet_logging()
    return asyncio.run(play())


if __name__ == "__main__":
    sys.exit(main())
