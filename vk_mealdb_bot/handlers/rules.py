"""Правила шагов диалога, общие для нескольких хендлеров."""
from __future__ import annotations

from vkbottle.bot import Message


def is_plain_text(message: Message) -> bool:
    """Текстовое сообщение без кнопочного payload.

    Шаги диалога ждут название, ингредиент или категорию: нажатие кнопки меню
    приходит с payload и обрабатывается отдельным хендлером.
    """
    if message.get_payload_json() is not None:
        return False
    return bool((message.text or "").strip())
