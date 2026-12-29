"""Загрузка фото блюд и отправка вложением ВКонтакте.

Картинка TheMealDB скачивается в память и передаётся загрузчику vkbottle.
Любая ошибка сети или загрузки возвращает None, и бот отвечает текстом без фото.
"""
from __future__ import annotations

from typing import Any

import requests

MAX_IMAGE_BYTES = 6_000_000


def download_image(url: str, timeout: float = 10.0) -> bytes | None:
    """Скачивает изображение по ссылке или возвращает None при ошибке."""
    if not url:
        return None
    try:
        response = requests.get(url, timeout=timeout)
    except requests.RequestException:
        return None
    if response.status_code != 200 or not response.content:
        return None
    if len(response.content) > MAX_IMAGE_BYTES:
        return None
    return response.content


async def try_upload_photo(uploader: Any, url: str, peer_id: int) -> str | None:
    """Пробует загрузить фото и вернуть строку вложения, иначе None."""
    data = download_image(url)
    if not data:
        return None
    try:
        return await uploader.upload(data, peer_id=peer_id)
    except Exception:
        return None
