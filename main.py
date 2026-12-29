"""Точка входа бота TheMealDB во ВКонтакте.

Файл запускает кулинарного бота через LongPoll API. Консольная проверка
клиента TheMealDB живёт в cli.py.
"""
from vk_mealdb_bot.bot import main

if __name__ == "__main__":
    raise SystemExit(main())
