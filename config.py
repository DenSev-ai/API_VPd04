"""Настройки проекта, значения читаются из .env через python-dotenv."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from exceptions import ConfigError

load_dotenv()

DEFAULT_TIMEOUT = 15.0
DEFAULT_RETRIES = 3
DEFAULT_API_KEY = "1"


def _text(name: str, default: str = "") -> str:
    return (os.getenv(name) or "").strip() or default


def _integer(name: str, default: int) -> int:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as error:
        raise ConfigError(f"{name} должно быть целым числом, получено {raw!r}") from error


def _number(name: str, default: float) -> float:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError as error:
        raise ConfigError(f"{name} должно быть числом, получено {raw!r}") from error


def _flag(name: str, default: bool) -> bool:
    raw = (os.getenv(name) or "").strip().lower()
    if not raw:
        return default
    return raw not in {"0", "false", "no", "off"}


@dataclass(frozen=True)
class Settings:
    """Все настройки запуска в одном объекте."""

    mealdb_api_key: str
    vk_bot_token: str
    vk_group_id: int
    request_timeout: float
    request_retries: int
    send_photo: bool
    bot_polling_wait: int
    bot_idle_stop_seconds: int
    bot_max_updates: int


def load_settings(*, require_vk: bool = False) -> Settings:
    """Собирает настройки из окружения и проверяет обязательные значения.

    Ключ TheMealDB читается из THEMEALDB_API_KEY, по умолчанию тестовый "1".
    Токен бота читается из VK_BOT_TOKEN, допускается имя VK_TOKEN.
    """
    api_key = _text("THEMEALDB_API_KEY", DEFAULT_API_KEY)
    vk_token = _text("VK_BOT_TOKEN") or _text("VK_TOKEN")

    missing = []
    if require_vk and not vk_token:
        missing.append("VK_BOT_TOKEN")
    if missing:
        raise ConfigError(
            "не заданы переменные окружения "
            + ", ".join(missing)
            + ". Файл .env лежит рядом с кодом, образец — .env.example."
        )

    return Settings(
        mealdb_api_key=api_key,
        vk_bot_token=vk_token,
        vk_group_id=_integer("VK_GROUP_ID", 0),
        request_timeout=_number("MEALDB_TIMEOUT", DEFAULT_TIMEOUT),
        request_retries=_integer("MEALDB_RETRIES", DEFAULT_RETRIES),
        send_photo=_flag("MEALDB_SEND_PHOTO", True),
        bot_polling_wait=_integer("BOT_POLLING_WAIT", 20),
        bot_idle_stop_seconds=_integer("BOT_IDLE_STOP_SECONDS", 0),
        bot_max_updates=_integer("BOT_MAX_UPDATES", 0),
    )
