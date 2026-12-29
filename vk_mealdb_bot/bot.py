"""Сборка и запуск кулинарного бота ВКонтакте на LongPoll API."""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import logging
import sys
from pathlib import Path

from vkbottle import BaseMiddleware
from vkbottle.bot import Bot, Message
from vkbottle.polling import BotPolling
from vkbottle.tools import PhotoMessageUploader

import console
from client import build_mealdb_api
from config import Settings, load_settings
from exceptions import ConfigError
from vk_mealdb_bot.handlers import register_all_handlers
from vk_mealdb_bot.services.meal_service import MealService
from vk_mealdb_bot.services.state_manager import ActivityTracker, StateManager

logger = logging.getLogger("vk_mealdb_bot")


def build_bot(
    settings: Settings,
    service: MealService | None = None,
    tracker: ActivityTracker | None = None,
) -> tuple[Bot, MealService, ActivityTracker, StateManager]:
    """Собирает бота: LongPoll, лейблер с хендлерами, middleware активности."""
    tracker = tracker or ActivityTracker()
    if service is None:
        service = MealService(build_mealdb_api(settings))

    polling = BotPolling(wait=settings.bot_polling_wait)
    bot = Bot(token=settings.vk_bot_token, polling=polling)
    bot.labeler.message_view.replace_mention = True
    bot.labeler.vbml_ignore_case = True

    states = StateManager(bot.state_dispenser)
    uploader = PhotoMessageUploader(bot.api) if settings.send_photo else None
    register_all_handlers(bot.labeler, service, states, uploader)

    class ActivityMiddleware(BaseMiddleware[Message]):
        """Отмечает обработанные сообщения для лимитов остановки."""

        async def post(self) -> None:
            if self.handlers:
                tracker.touch()
                logger.info("Обработано сообщений: %s", tracker.updates)

    bot.labeler.message_view.register_middleware(ActivityMiddleware)
    return bot, service, tracker, states


async def _watchdog(bot: Bot, tracker: ActivityTracker, settings: Settings) -> None:
    """Останавливает опрос по лимиту простоя или числа обработанных сообщений."""
    idle_limit = settings.bot_idle_stop_seconds
    update_limit = settings.bot_max_updates
    if not idle_limit and not update_limit:
        return
    while True:
        await asyncio.sleep(1)
        if update_limit and tracker.updates >= update_limit:
            logger.info("Достигнут лимит BOT_MAX_UPDATES=%s, опрос останавливается", update_limit)
            bot.polling.stop()
            return
        if idle_limit and tracker.idle_seconds() >= idle_limit:
            logger.info(
                "Простой %s с достиг предела BOT_IDLE_STOP_SECONDS=%s, опрос останавливается",
                round(tracker.idle_seconds()),
                idle_limit,
            )
            bot.polling.stop()
            return


def setup_logging(log_file: str | None, level_name: str = "INFO") -> None:
    """Единый журнал через стандартный logging для модулей проекта и vkbottle."""
    level = getattr(logging, level_name.upper(), logging.INFO)
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if log_file:
        path = Path(log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(path, encoding="utf-8"))
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )
    attach_vkbottle_logger(log_file, level_name)


def attach_vkbottle_logger(log_file: str | None, level_name: str) -> None:
    """Переводит записи vkbottle в общий журнал проекта."""
    vkbottle_logger = logging.getLogger("vkbottle")
    for handler in list(vkbottle_logger.handlers):
        vkbottle_logger.removeHandler(handler)
    vkbottle_logger.setLevel(logging.NOTSET)
    vkbottle_logger.propagate = True
    try:
        from loguru import logger as loguru_logger
    except ImportError:
        return
    loguru_logger.remove()
    loguru_logger.add(
        sys.stderr,
        level=level_name.upper(),
        format="{time:HH:mm:ss} {level} {name}: {message}",
    )
    if log_file:
        loguru_logger.add(
            log_file,
            encoding="utf-8",
            level=level_name.upper(),
            format="{time:YYYY-MM-DD HH:mm:ss} {level} {name}: {message}",
        )


def quiet_logging() -> None:
    """Глушит служебный журнал vkbottle для чистых прогонов демо и проверок."""
    vkbottle_logger = logging.getLogger("vkbottle")
    for handler in list(vkbottle_logger.handlers):
        vkbottle_logger.removeHandler(handler)
    vkbottle_logger.setLevel(logging.WARNING)
    vkbottle_logger.propagate = False
    try:
        from loguru import logger as loguru_logger
    except ImportError:
        return
    loguru_logger.remove()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Аргументы запуска бота."""
    parser = argparse.ArgumentParser(description="Кулинарный бот ВКонтакте на LongPoll API")
    parser.add_argument(
        "--log-file",
        default="",
        help="файл журнала запуска, например docs/vk_live_run.txt",
    )
    parser.add_argument(
        "--idle-stop",
        type=int,
        default=None,
        help="остановиться после стольких секунд без сообщений, 0 снимает лимит",
    )
    parser.add_argument(
        "--max-updates",
        type=int,
        default=None,
        help="остановиться после стольких обработанных сообщений, 0 снимает лимит",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="уровень журнала: DEBUG, INFO, WARNING",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Запуск бота. Код возврата 0 при штатной остановке."""
    args = parse_args(argv)
    console.setup()
    setup_logging(args.log_file or None, args.log_level)

    try:
        settings = load_settings(require_vk=True)
    except ConfigError as error:
        logger.error("Ошибка конфигурации. Причина: %s", error)
        return 1
    if args.idle_stop is not None:
        settings = dataclasses.replace(settings, bot_idle_stop_seconds=args.idle_stop)
    if args.max_updates is not None:
        settings = dataclasses.replace(settings, bot_max_updates=args.max_updates)

    bot, service, tracker, _states = build_bot(settings)
    bot.startup_tasks.append(_watchdog(bot, tracker, settings))
    logger.info(
        "Запуск бота. LongPoll, лимит простоя %s с, лимит сообщений %s",
        settings.bot_idle_stop_seconds or "нет",
        settings.bot_max_updates or "нет",
    )
    try:
        bot.run()
    except KeyboardInterrupt:
        logger.info("Остановка по Ctrl+C")
    finally:
        logger.info(
            "Бот остановлен. Обработано сообщений: %s, время работы %.1f с",
            tracker.updates,
            tracker.uptime_seconds(),
        )
        service.api.close()
    return 0

