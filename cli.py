"""Консольная проверка клиента TheMealDB.

Команды: categories, random, search <название>, ingredient <ингредиент>,
category <категория>, demo. Живые данные идут в TheMealDB, ключ берётся из .env.
"""
from __future__ import annotations

import argparse

import console
from client import build_mealdb_api
from exceptions import MealDBError
from vk_mealdb_bot.services.formatter import (
    format_categories,
    format_error,
    format_meal,
    format_meal_list,
)
from vk_mealdb_bot.services.meal_service import MealService


def _print(title: str, text: str) -> None:
    """Печатает блок вывода с заголовком."""
    print(f"=== {title} ===")
    print(text)
    print()


def run_random(service: MealService) -> None:
    """Случайное блюдо с полным рецептом."""
    _print("Случайное блюдо", format_meal(service.random()))


def run_search(service: MealService, name: str) -> None:
    """Поиск рецепта по названию."""
    _print(f"Поиск по названию: {name}", format_meal(service.by_name(name)))


def run_ingredient(service: MealService, name: str) -> None:
    """Список блюд по ингредиенту."""
    _print(f"По ингредиенту: {name}", format_meal_list(service.by_ingredient(name), "Блюда по ингредиенту"))


def run_category(service: MealService, name: str) -> None:
    """Список блюд категории."""
    _print(f"Категория: {name}", format_meal_list(service.by_category(name), "Блюда категории"))


def run_categories(service: MealService) -> None:
    """Список категорий TheMealDB."""
    _print("Категории", format_categories(service.categories()))


def run_demo(service: MealService) -> int:
    """Демонстрационный прогон: категории, случайное блюдо, поиск и списки."""
    print("=== Демонстрационный прогон TheMealDB ===")
    run_categories(service)
    run_random(service)
    run_search(service, "Arrabiata")
    run_ingredient(service, "chicken_breast")
    run_category(service, "Seafood")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Аргументы консольных команд."""
    parser = argparse.ArgumentParser(description="Консольная проверка клиента TheMealDB")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("categories", help="список категорий")
    sub.add_parser("random", help="случайное блюдо")
    search = sub.add_parser("search", help="поиск по названию блюда")
    search.add_argument("name")
    ingredient = sub.add_parser("ingredient", help="блюда по ингредиенту")
    ingredient.add_argument("name")
    category = sub.add_parser("category", help="блюда категории")
    category.add_argument("name")
    sub.add_parser("demo", help="демонстрационный прогон")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI. Код возврата 0 при успехе."""
    console.setup()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    service = MealService(build_mealdb_api())
    try:
        if args.command == "categories":
            run_categories(service)
        elif args.command == "random":
            run_random(service)
        elif args.command == "search":
            run_search(service, args.name)
        elif args.command == "ingredient":
            run_ingredient(service, args.name)
        elif args.command == "category":
            run_category(service, args.name)
        elif args.command == "demo":
            return run_demo(service)
    except MealDBError as error:
        print(format_error(error))
        return 1
    finally:
        service.api.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
