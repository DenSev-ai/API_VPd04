"""Неинтерактивный прогон диалога бота через роутер vkbottle.

Транспорт ВКонтакте подменяется классом FakeApi: исходящие сообщения
записываются в список, сеть не используется. Лейблер, хендлеры, клавиатуры,
FSM-состояния и middleware остаются настоящими, поэтому прогон проверяет
реальный маршрут сообщения от кнопки до ответа.
"""
from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

from vkbottle.bot import Bot

GROUP_ID = 244645033
PEER_ID = 2_000_000_001


class FakeMessages:
    """Подмена раздела messages в VK API."""

    def __init__(self, sink: list[dict[str, Any]]) -> None:
        self.sink = sink

    @staticmethod
    def get_set_params(params: dict[str, Any]) -> dict[str, Any]:
        """Отбрасывает None и служебные ключи, как настоящий vkbottle."""
        return {
            key: value
            for key, value in params.items()
            if key not in {"self", "kwargs"} and value is not None
        }

    async def send(self, **params: Any) -> list[Any]:
        """Записывает исходящее сообщение вместо отправки во ВКонтакте."""
        self.sink.append(params)
        return [SimpleNamespace(message_id=len(self.sink))]


class FakeApi:
    """Минимальная подмена VK API для офлайн-прогона диалога."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []
        self.messages = FakeMessages(self.sent)


def make_event(text: str = "", *, payload: dict[str, Any] | None = None, message_id: int = 1) -> dict[str, Any]:
    """Собирает событие message_new в формате LongPoll Bots API."""
    message: dict[str, Any] = {
        "id": message_id,
        "conversation_message_id": message_id,
        "date": 1767000000 + message_id,
        "peer_id": PEER_ID,
        "from_id": PEER_ID,
        "text": text,
        "version": 1,
        "out": 0,
        "fwd_messages": [],
        "attachments": [],
    }
    if payload is not None:
        message["payload"] = json.dumps(payload, ensure_ascii=False)
    return {
        "type": "message_new",
        "object": {"message": message, "client_info": {}},
        "group_id": GROUP_ID,
        "event_id": str(message_id),
        "v": "5.199",
    }


def find_button(keyboard_json: str, label_prefix: str) -> tuple[str, dict[str, Any]]:
    """Находит подпись и payload кнопки по началу подписи."""
    keyboard = json.loads(keyboard_json)
    for row in keyboard.get("buttons", []):
        for button in row:
            action = button.get("action", {})
            label = action.get("label", "")
            if label.startswith(label_prefix):
                payload = action.get("payload")
                if isinstance(payload, str):
                    payload = json.loads(payload)
                return label, payload
    raise LookupError(f"кнопка «{label_prefix}» не найдена в клавиатуре")


class DialogRunner:
    """Отправляет сообщения боту через роутер и возвращает ответы бота."""

    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.api = FakeApi()
        self.counter = 0

    async def send(self, text: str = "", *, payload: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Отправляет сообщение и возвращает новые исходящие ответы бота."""
        self.counter += 1
        start = len(self.api.sent)
        event = make_event(text, payload=payload, message_id=self.counter)
        await self.bot.router.route(event, self.api)
        return self.api.sent[start:]

    async def press(self, label_prefix: str, keyboard_json: str) -> list[dict[str, Any]]:
        """Нажимает кнопку: шлёт сообщение с подписью и payload этой кнопки."""
        label, payload = find_button(keyboard_json, label_prefix)
        return await self.send(label, payload=payload)

    def texts(self, answers: list[dict[str, Any]]) -> list[str]:
        """Тексты ответов бота без служебных параметров."""
        return [str(item.get("message", "")) for item in answers]
