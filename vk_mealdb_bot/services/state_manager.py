"""Состояния диалога и счётчик активности бота."""
from __future__ import annotations

import time
from typing import Any

from vkbottle import BaseStateGroup


class BotStates(BaseStateGroup):
    """Состояния шагов диалога."""

    MAIN_MENU = "main_menu"
    WAITING_SEARCH = "awaiting_search"
    WAITING_INGREDIENT = "awaiting_ingredient"
    WAITING_CATEGORY = "awaiting_category"
    WAITING_PICK = "awaiting_pick"


class StateManager:
    """Переключает состояния диалога поверх диспенсера vkbottle."""

    def __init__(self, dispenser: Any) -> None:
        self.dispenser = dispenser

    async def set_state(self, peer_id: int, state: BotStates | None, **payload: Any) -> None:
        """Записывает состояние шага диалога или очищает его при state=None."""
        if state is None:
            await self.dispenser.delete(peer_id)
            return
        await self.dispenser.set(peer_id, state, **payload)

    async def reset(self, peer_id: int) -> None:
        """Возвращает диалог в главное меню без активного шага."""
        await self.dispenser.delete(peer_id)

    async def current_state(self, peer_id: int) -> str | None:
        """Текущее состояние в виде строки или None."""
        peer = await self.dispenser.get(peer_id)
        return str(peer.state) if peer else None

    async def get_payload(self, peer_id: int) -> dict[str, Any]:
        """Payload активного состояния, например список блюд для выбора."""
        peer = await self.dispenser.get(peer_id)
        return dict(getattr(peer, "payload", {}) or {})


class ActivityTracker:
    """Считает обработанные сообщения и время последней активности бота."""

    def __init__(self) -> None:
        self.updates = 0
        self.started_at = time.monotonic()
        self.last_activity = time.monotonic()

    def touch(self) -> None:
        """Отмечает обработанное сообщение."""
        self.updates += 1
        self.last_activity = time.monotonic()

    def idle_seconds(self) -> float:
        """Сколько секунд прошло с последнего обработанного сообщения."""
        return time.monotonic() - self.last_activity

    def uptime_seconds(self) -> float:
        """Сколько секунд бот работает с момента запуска."""
        return time.monotonic() - self.started_at
